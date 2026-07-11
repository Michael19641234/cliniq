"""
Rule-based urgency triage for patient self-reported symptom checks.

Lives in Django (not the FastAPI ML service) because it's a clinical
business rule, not a model-inference concern -- same pattern as the
critical-lab-threshold checker in apps/notifications/services.py.

Disease labels and symptom names referenced here must match
cdss-ml/common/vocab.py by convention (same convention already used between
apps/inference/feature_builder.py and the ML vocab).
"""
from apps.clinical.models import ClinicalRecord

# Mirrors common.vocab.DANGEROUS_DISEASES in cdss-ml.
DANGEROUS_DISEASES = {
    "Cholera", "Malaria", "Bacterial meningitis", "Yellow fever",
    "Typhoid fever", "Dengue fever", "Rabies", "Severe acute malnutrition",
    "Sickle cell crisis", "Appendicitis",
}

DANGEROUS_DISEASE_PROBABILITY_THRESHOLD = 0.25
MODERATE_PROBABILITY_THRESHOLD = 0.4

# Each entry: a set of symptoms that, if ALL present, is a red flag on its own
# regardless of what the model predicts.
RED_FLAG_SYMPTOM_COMBOS = [
    {"neck_stiffness", "fever"},
    {"confusion", "fever"},
    {"seizure"},
    {"watery_diarrhea", "reduced_urination"},
    {"bleeding_gums", "fever"},
    {"blood_in_urine", "fever"},
]

URGENCY_MESSAGES = {
    ClinicalRecord.Urgency.IMMEDIATE: (
        "Your symptoms may indicate a condition that can worsen quickly. "
        "Please seek care at the nearest clinic or hospital now -- do not wait until tomorrow."
    ),
    ClinicalRecord.Urgency.WITHIN_24H: (
        "Your symptoms warrant a clinical evaluation soon. Please see a doctor within the next 24 hours."
    ),
    ClinicalRecord.Urgency.ROUTINE: (
        "Your symptoms don't suggest an emergency, but only a clinician can confirm what's going on -- "
        "please follow up with a doctor when you can."
    ),
}


def _has_red_flag_symptoms(symptoms):
    symptom_set = set(symptoms)
    return any(combo <= symptom_set for combo in RED_FLAG_SYMPTOM_COMBOS)


def compute_urgency(diagnoses, symptoms):
    """`diagnoses` is the list of dicts returned by FastAPI's /infer/
    response (rank, disease_label, probability, ...). Returns
    (ClinicalRecord.Urgency value, human-readable message)."""
    if _has_red_flag_symptoms(symptoms):
        level = ClinicalRecord.Urgency.IMMEDIATE
        return level, URGENCY_MESSAGES[level]

    top_diagnosis = next((d for d in diagnoses if d["rank"] == 1), None)
    if top_diagnosis:
        is_dangerous = (
            top_diagnosis["disease_label"] in DANGEROUS_DISEASES
            and top_diagnosis["probability"] >= DANGEROUS_DISEASE_PROBABILITY_THRESHOLD
        )
        if is_dangerous:
            level = ClinicalRecord.Urgency.IMMEDIATE
            return level, URGENCY_MESSAGES[level]

        if top_diagnosis["probability"] >= MODERATE_PROBABILITY_THRESHOLD:
            level = ClinicalRecord.Urgency.WITHIN_24H
            return level, URGENCY_MESSAGES[level]

    level = ClinicalRecord.Urgency.ROUTINE
    return level, URGENCY_MESSAGES[level]
