"""
ClinicalPreprocessor: turns a raw clinical payload (symptom names, lab
values, demographics) into the fixed-width numeric feature vector XGBoost
was trained on. Fit once during training (to learn lab medians for
imputation) and saved as `model/preprocessor_pipeline.joblib`; the FastAPI
service loads the same fitted instance so encoding is identical at
inference time.
"""
import numpy as np

from common.vocab import AGE_BUCKETS, GENDERS, LAB_VOCAB, SYMPTOM_VOCAB, age_bucket

_AGE_RISK_WEIGHT = {"child": 0.5, "young_adult": 1.0, "middle_age": 1.5, "senior": 2.5}
_FEVER_IDX = SYMPTOM_VOCAB.index("fever")
_COUGH_IDX = SYMPTOM_VOCAB.index("cough")


class ClinicalPreprocessor:
    def __init__(self):
        self.lab_medians_ = {lab: 0.0 for lab in LAB_VOCAB}

    def fit(self, records):
        for lab in LAB_VOCAB:
            values = [
                float(r["lab_values"][lab])
                for r in records
                if r.get("lab_values", {}).get(lab) is not None
            ]
            self.lab_medians_[lab] = float(np.median(values)) if values else 0.0
        return self

    @property
    def feature_names_(self):
        names = list(SYMPTOM_VOCAB)
        names += [f"lab_{lab}" for lab in LAB_VOCAB]
        names += [f"age_group_{bucket[0]}" for bucket in AGE_BUCKETS]
        names += [f"gender_{g}" for g in GENDERS]
        names += ["chronic_count", "symptom_count", "fever_and_cough", "age_chronic_risk_score"]
        return names

    def transform(self, records):
        return np.vstack([self._transform_one(r) for r in records])

    def _transform_one(self, record):
        symptoms = set(record.get("symptoms") or [])
        symptom_vec = np.array([1.0 if s in symptoms else 0.0 for s in SYMPTOM_VOCAB])

        lab_values = record.get("lab_values") or {}
        lab_vec = np.array(
            [
                float(lab_values[lab]) if lab_values.get(lab) is not None else self.lab_medians_[lab]
                for lab in LAB_VOCAB
            ]
        )

        age = int(record.get("age") or 0)
        bucket = age_bucket(age)
        age_vec = np.array([1.0 if b[0] == bucket else 0.0 for b in AGE_BUCKETS])

        gender = (record.get("gender") or "OTHER").upper()
        if gender not in GENDERS:
            gender = "OTHER"
        gender_vec = np.array([1.0 if g == gender else 0.0 for g in GENDERS])

        chronic_flags = record.get("chronic_flags") or []
        chronic_count = float(len(chronic_flags))
        symptom_count = float(symptom_vec.sum())
        fever_and_cough = float(bool(symptom_vec[_FEVER_IDX]) and bool(symptom_vec[_COUGH_IDX]))
        age_chronic_risk_score = _AGE_RISK_WEIGHT[bucket] * chronic_count

        engineered = np.array([chronic_count, symptom_count, fever_and_cough, age_chronic_risk_score])

        return np.concatenate([symptom_vec, lab_vec, age_vec, gender_vec, engineered])
