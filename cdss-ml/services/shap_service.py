from typing import List

import numpy as np
import xgboost as xgb

from services.inference_service import ModelBundle


def compute_shap_raw(bundle: ModelBundle, feature_vector: np.ndarray):
    """Computes exact SHAP contributions via XGBoost's own native
    pred_contribs path (the same tree_path_dependent TreeExplainer
    algorithm, implemented in XGBoost's C++ core) rather than the `shap`
    package -- avoids the numba/llvmlite dependency chain that package
    pulls in, which was pushing the service well past Render's free-tier
    512MB memory limit. Output shape is (n_samples, n_classes, n_features+1)
    for multi-class models, or (n_samples, n_features+1) for single-output;
    the trailing column in the last axis is the bias/base-value term.
    """
    booster = bundle.model.get_booster()
    dmatrix = xgb.DMatrix(feature_vector)
    return booster.predict(dmatrix, pred_contribs=True)


def top5_from_raw(bundle: ModelBundle, raw_shap, class_index: int, top_n: int = 5) -> List[dict]:
    """Extracts the top-N contributing features for one predicted class from
    an already-computed SHAP result, as [{"feature": name, "value": v}, ...]
    sorted by |contribution|."""
    raw_shap = np.asarray(raw_shap)
    if raw_shap.ndim == 3:
        # (n_samples, n_classes, n_features+1) -- drop the trailing bias column.
        class_shap = raw_shap[0, class_index, :-1]
    else:
        # Binary/single-output fallback: (n_samples, n_features+1).
        class_shap = raw_shap[0, :-1]

    feature_names = bundle.preprocessor.feature_names_
    top_indices = np.argsort(np.abs(class_shap))[-top_n:][::-1]

    return [{"feature": feature_names[i], "value": float(class_shap[i])} for i in top_indices]
