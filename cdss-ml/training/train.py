"""
Trains the ClinIQ XGBoost multi-class diagnosis classifier and saves the
three artefacts the FastAPI service loads at startup:
    model/xgboost_model.joblib
    model/shap_explainer.joblib
    model/preprocessor_pipeline.joblib
plus model/class_vocabulary.json and model/treatment_pathways.json.

By default trains on the synthetic DDXPlus-shaped dataset (generated on the
fly if missing) so this runs fully offline in minutes. Pass --real to train
on the actual DDXPlus dataset fetched by training/download_ddxplus.py.
"""
import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.preprocessing import ClinicalPreprocessor
from common.treatment_pathways import TREATMENT_PATHWAYS
from common.vocab import DISEASE_LABELS, DISEASES
from training.generate_synthetic_data import OUTPUT_PATH as SYNTHETIC_DATA_PATH
from training.generate_synthetic_data import generate as generate_synthetic_data

ML_ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = ML_ROOT / "model"
REAL_DATA_PATH = ML_ROOT / "data" / "ddxplus_processed.csv"

LABEL_TO_INDEX = {label: idx for idx, label in enumerate(DISEASE_LABELS)}


def _load_dataframe(use_real: bool) -> pd.DataFrame:
    if use_real:
        if not REAL_DATA_PATH.exists():
            raise FileNotFoundError(
                f"{REAL_DATA_PATH} not found. Run training/download_ddxplus.py first to fetch "
                "and preprocess the real DDXPlus dataset."
            )
        return pd.read_csv(REAL_DATA_PATH)

    if not SYNTHETIC_DATA_PATH.exists():
        generate_synthetic_data()
    return pd.read_csv(SYNTHETIC_DATA_PATH)


def _dataframe_to_records(df: pd.DataFrame):
    records = []
    for _, row in df.iterrows():
        records.append(
            {
                "symptoms": json.loads(row["symptoms"]),
                "lab_values": json.loads(row["lab_values"]),
                "age": row["age"],
                "gender": row["gender"],
                "chronic_flags": json.loads(row["chronic_flags"]),
            }
        )
    return records


def _top_k_accuracy(y_true, proba, k):
    top_k_preds = np.argsort(proba, axis=1)[:, -k:]
    hits = [y_true[i] in top_k_preds[i] for i in range(len(y_true))]
    return float(np.mean(hits))


def train(use_real=False, n_estimators=800, max_depth=8, learning_rate=0.05):
    df = _load_dataframe(use_real)
    records = _dataframe_to_records(df)
    labels = df["disease_label"].map(LABEL_TO_INDEX).to_numpy()

    train_idx, test_idx = train_test_split(
        np.arange(len(records)), test_size=0.2, random_state=42, stratify=labels
    )
    train_records = [records[i] for i in train_idx]
    test_records = [records[i] for i in test_idx]
    y_train, y_test = labels[train_idx], labels[test_idx]

    preprocessor = ClinicalPreprocessor().fit(train_records)
    X_train = preprocessor.transform(train_records)
    X_test = preprocessor.transform(test_records)

    model = XGBClassifier(
        objective="multi:softprob",
        num_class=len(DISEASES),
        n_estimators=n_estimators,
        max_depth=max_depth,
        learning_rate=learning_rate,
        eval_metric="mlogloss",
        n_jobs=-1,
        random_state=42,
    )
    model.fit(X_train, y_train)

    proba = model.predict_proba(X_test)
    y_pred = np.argmax(proba, axis=1)
    top1 = float(np.mean(y_pred == y_test))
    top3 = _top_k_accuracy(y_test, proba, 3)
    top5 = _top_k_accuracy(y_test, proba, 5)
    macro_f1 = float(f1_score(y_test, y_pred, average="macro"))

    print("=== Evaluation ===")
    print(f"Top-1 accuracy: {top1:.4f}")
    print(f"Top-3 accuracy: {top3:.4f}")
    print(f"Top-5 accuracy: {top5:.4f}")
    print(f"Macro F1:       {macro_f1:.4f}")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_DIR / "xgboost_model.joblib")
    joblib.dump(preprocessor, MODEL_DIR / "preprocessor_pipeline.joblib")
    # The SHAP TreeExplainer is intentionally NOT persisted here: for a
    # multi-class XGBoost model its pickled size balloons to gigabytes,
    # which breaks git/GitHub pushes and Docker image builds. It's
    # reconstructed instead at service startup in inference_service.py via
    # shap.TreeExplainer(model) -- fast, deterministic, and identical output.

    class_vocabulary = {
        str(idx): {"disease_label": label, "icd10_code": icd10} for idx, (label, icd10) in enumerate(DISEASES)
    }
    (MODEL_DIR / "class_vocabulary.json").write_text(json.dumps(class_vocabulary, indent=2))
    (MODEL_DIR / "treatment_pathways.json").write_text(json.dumps(TREATMENT_PATHWAYS, indent=2))

    print(f"\nSaved model artefacts to {MODEL_DIR}")
    return {"top1": top1, "top3": top3, "top5": top5, "macro_f1": macro_f1}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the ClinIQ XGBoost diagnosis model.")
    parser.add_argument("--real", action="store_true", help="Train on the real DDXPlus dataset instead of synthetic.")
    parser.add_argument("--n-estimators", type=int, default=800)
    parser.add_argument("--max-depth", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=0.05)
    args = parser.parse_args()

    train(
        use_real=args.real,
        n_estimators=args.n_estimators,
        max_depth=args.max_depth,
        learning_rate=args.learning_rate,
    )
