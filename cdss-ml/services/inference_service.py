import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

import joblib
import numpy as np
import shap

DEFAULT_MODEL_DIR = Path(os.environ.get("MODEL_DIR", Path(__file__).resolve().parent.parent / "model"))


@dataclass
class ModelBundle:
    model: object
    explainer: object
    preprocessor: object
    class_vocabulary: dict
    treatment_pathways: dict


def load_model_bundle(model_dir: Path = DEFAULT_MODEL_DIR) -> ModelBundle:
    model_dir = Path(model_dir)
    model = joblib.load(model_dir / "xgboost_model.joblib")
    # Built fresh from the model rather than unpickled from disk: a saved
    # TreeExplainer for a multi-class XGBoost model balloons to gigabytes
    # (its internal tree representation duplicates per-class leaf data),
    # while reconstructing it here is fast and deterministic -- identical
    # output to shap.TreeExplainer(model) used when the model was trained.
    explainer = shap.TreeExplainer(model)
    preprocessor = joblib.load(model_dir / "preprocessor_pipeline.joblib")
    class_vocabulary = json.loads((model_dir / "class_vocabulary.json").read_text())
    treatment_pathways = json.loads((model_dir / "treatment_pathways.json").read_text())
    return ModelBundle(
        model=model,
        explainer=explainer,
        preprocessor=preprocessor,
        class_vocabulary=class_vocabulary,
        treatment_pathways=treatment_pathways,
    )


def encode_input(bundle: ModelBundle, clinical_input) -> np.ndarray:
    record = {
        "symptoms": clinical_input.symptoms,
        "lab_values": clinical_input.lab_values,
        "age": clinical_input.age,
        "gender": clinical_input.gender,
        "chronic_flags": clinical_input.chronic_flags,
    }
    return bundle.preprocessor.transform([record])


def predict_top5(bundle: ModelBundle, feature_vector: np.ndarray) -> List[Tuple[int, float]]:
    """Returns [(class_index, probability), ...] for the 5 most probable
    classes, ranked highest probability first."""
    proba = bundle.model.predict_proba(feature_vector)[0]
    top5_indices = np.argsort(proba)[-5:][::-1]
    return [(int(idx), float(proba[idx])) for idx in top5_indices]
