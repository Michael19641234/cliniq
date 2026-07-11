"""
Builds the clinical feature payload Django sends to the FastAPI ML service.

Django assembles the *clinical* feature vector (symptoms, labs, demographics)
from the patient + clinical record; the FastAPI service owns the ML-specific
encoding (mapping symptom names to its trained 128-dim vocabulary, one-hot
antecedents, imputation, engineered features) since that encoding is coupled
to the trained model artefacts, not to clinical data modelling.
"""
from datetime import date


def _calculate_age(date_of_birth):
    today = date.today()
    return today.year - date_of_birth.year - (
        (today.month, today.day) < (date_of_birth.month, date_of_birth.day)
    )


def build_inference_payload(record):
    patient = record.patient
    return {
        "symptoms": record.symptoms,
        "lab_values": record.lab_values,
        "vital_signs": record.vital_signs,
        "age": _calculate_age(patient.date_of_birth),
        "gender": patient.gender,
        "chronic_flags": patient.chronic_conditions,
    }
