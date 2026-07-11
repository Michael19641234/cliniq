from typing import List

import numpy as np

from services.inference_service import ModelBundle


def compute_shap_raw(bundle: ModelBundle, feature_vector: np.ndarray):
    """Runs the SHAP TreeExplainer once per request; reused across all 5
    ranked diagnoses via `top5_from_raw` to avoid recomputing per-class."""
    return bundle.explainer.shap_values(feature_vector)


def top5_from_raw(bundle: ModelBundle, raw_shap, class_index: int, top_n: int = 5) -> List[dict]:
    """Extracts the top-N contributing features for one predicted class from
    an already-computed SHAP result, as [{"feature": name, "value": v}, ...]
    sorted by |contribution|."""
    if isinstance(raw_shap, list):
        # One array per class: shape (n_samples, n_features).
        class_shap = np.asarray(raw_shap[class_index])[0]
    else:
        raw_shap = np.asarray(raw_shap)
        if raw_shap.ndim == 3:
            # (n_samples, n_features, n_classes)
            class_shap = raw_shap[0, :, class_index]
        else:
            # Binary/single-output fallback: (n_samples, n_features).
            class_shap = raw_shap[0]

    feature_names = bundle.preprocessor.feature_names_
    top_indices = np.argsort(np.abs(class_shap))[-top_n:][::-1]

    return [{"feature": feature_names[i], "value": float(class_shap[i])} for i in top_indices]
