"""
Generates a DDXPlus-shaped synthetic dataset so the full ClinIQ ML pipeline
(preprocessing -> XGBoost -> SHAP) can be trained and validated fully
offline. Each of the 49 disease classes gets a procedurally generated but
seed-fixed "clinical profile" (signature symptoms, lab shifts, age/gender
skew), so labels are learnable from features rather than pure noise, while
still being clearly synthetic rather than real patient data.

Run directly, or import `generate()` from train.py.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.vocab import DISEASES, LAB_VOCAB, SYMPTOM_VOCAB

SEED = 42
SAMPLES_PER_DISEASE = 500
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "synthetic_clinical_data.csv"

LAB_BASELINE = {
    "potassium": (4.2, 0.4),
    "sodium": (140.0, 3.0),
    "glucose": (95.0, 15.0),
    "creatinine": (0.9, 0.2),
    "wbc": (7.0, 1.5),
    "spo2": (98.0, 1.0),
    "hemoglobin": (14.0, 1.2),
    "crp": (3.0, 2.0),
}

CHRONIC_CONDITIONS_POOL = [
    "hypertension", "type_2_diabetes", "asthma", "copd", "chronic_kidney_disease",
    "coronary_artery_disease", "obesity", "hyperlipidemia", "hypothyroidism", "osteoarthritis",
]

# Hand-authored clinical profiles for the headline endemic diseases, instead
# of leaving them to pure procedural randomization -- these six are the ones
# the patient-facing urgency banner cares most about getting right.
MANUAL_PROFILES = {
    "Malaria": {
        "signature_symptoms": ["fever", "chills", "sweating_episodes", "headache", "joint_pain", "fatigue", "vomiting"],
        "lab_shifts": {"hemoglobin": -1.5, "wbc": -0.5},
        "age_mean": 20.0, "age_std": 15.0, "female_ratio": 0.5, "chronic_rate": 0.1,
    },
    "Cholera": {
        "signature_symptoms": ["watery_diarrhea", "vomiting", "abdominal_cramps", "reduced_urination", "dizziness", "muscle_ache"],
        "lab_shifts": {"sodium": -1.5, "potassium": -1.5, "creatinine": 1.5},
        "age_mean": 30.0, "age_std": 20.0, "female_ratio": 0.5, "chronic_rate": 0.05,
    },
    "Typhoid fever": {
        "signature_symptoms": ["fever", "abdominal_pain", "headache", "loss_of_appetite", "constipation", "rash", "fatigue"],
        "lab_shifts": {"wbc": -1.0},
        "age_mean": 25.0, "age_std": 15.0, "female_ratio": 0.5, "chronic_rate": 0.05,
    },
    "Dengue fever": {
        "signature_symptoms": ["fever", "headache", "joint_pain", "muscle_ache", "rash", "bleeding_gums", "nausea"],
        "lab_shifts": {"wbc": -1.5, "hemoglobin": 0.5},
        "age_mean": 28.0, "age_std": 15.0, "female_ratio": 0.5, "chronic_rate": 0.05,
    },
    "Yellow fever": {
        "signature_symptoms": ["fever", "jaundice", "headache", "muscle_ache", "bleeding_gums", "nausea", "vomiting"],
        "lab_shifts": {"creatinine": 1.0, "wbc": -1.0},
        "age_mean": 30.0, "age_std": 18.0, "female_ratio": 0.45, "chronic_rate": 0.05,
    },
    "Bacterial meningitis": {
        "signature_symptoms": ["fever", "neck_stiffness", "headache", "sensitivity_to_light", "confusion", "vomiting", "seizure"],
        "lab_shifts": {"wbc": 2.0},
        "age_mean": 15.0, "age_std": 15.0, "female_ratio": 0.5, "chronic_rate": 0.05,
    },
}


def _build_disease_profiles(rng):
    profiles = {}
    for label, icd10 in DISEASES:
        manual = MANUAL_PROFILES.get(label)
        if manual is not None:
            profiles[label] = {"icd10": icd10, **manual}
            continue

        n_signature = int(rng.integers(3, 7))
        signature_symptoms = list(rng.choice(SYMPTOM_VOCAB, size=n_signature, replace=False))

        n_lab_shifts = int(rng.integers(1, 3))
        lab_shifts = {}
        for lab in rng.choice(LAB_VOCAB, size=n_lab_shifts, replace=False):
            direction = rng.choice([-1.0, 1.0])
            magnitude = rng.uniform(1.0, 2.5)
            lab_shifts[lab] = float(direction * magnitude)

        profiles[label] = {
            "icd10": icd10,
            "signature_symptoms": signature_symptoms,
            "lab_shifts": lab_shifts,
            "age_mean": float(rng.uniform(20, 70)),
            "age_std": float(rng.uniform(8, 20)),
            "female_ratio": float(rng.uniform(0.35, 0.65)),
            "chronic_rate": float(rng.uniform(0.05, 0.5)),
        }
    return profiles


def _sample_row(rng, label, profile):
    symptoms = [s for s in SYMPTOM_VOCAB if rng.random() < (0.65 if s in profile["signature_symptoms"] else 0.04)]

    lab_values = {}
    for lab, (mean, std) in LAB_BASELINE.items():
        shift = profile["lab_shifts"].get(lab, 0.0)
        lab_values[lab] = round(float(rng.normal(mean + shift * std, std)), 2)

    age = int(np.clip(rng.normal(profile["age_mean"], profile["age_std"]), 1, 95))
    gender = "FEMALE" if rng.random() < profile["female_ratio"] else str(rng.choice(["MALE", "OTHER"], p=[0.97, 0.03]))

    n_chronic = int(rng.binomial(len(CHRONIC_CONDITIONS_POOL), profile["chronic_rate"]))
    chronic_flags = list(rng.choice(CHRONIC_CONDITIONS_POOL, size=n_chronic, replace=False))

    return {
        "symptoms": json.dumps(symptoms),
        "lab_values": json.dumps(lab_values),
        "age": age,
        "gender": gender,
        "chronic_flags": json.dumps(chronic_flags),
        "disease_label": label,
    }


def generate(samples_per_disease=SAMPLES_PER_DISEASE, seed=SEED, output_path=OUTPUT_PATH):
    rng = np.random.default_rng(seed)
    profiles = _build_disease_profiles(rng)

    rows = [
        _sample_row(rng, label, profiles[label])
        for label, _ in DISEASES
        for _ in range(samples_per_disease)
    ]

    df = pd.DataFrame(rows).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Wrote {len(df)} synthetic rows across {len(DISEASES)} classes to {output_path}")
    return df


if __name__ == "__main__":
    generate()
