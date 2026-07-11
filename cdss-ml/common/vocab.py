"""
Shared vocabulary for the ClinIQ ML pipeline: the exact symptom/lab feature
names and disease class list used by both training (train.py) and inference
(services/inference_service.py, shap_service.py) so encoding stays consistent
between the two. Also mirrors the LOINC lab names and a subset of disease
labels the Django `fhir_adapter.py` already knows SNOMED codes for.

Disease/symptom list is weighted toward the disease burden common across
Sub-Saharan Africa (malaria, cholera, typhoid, dengue, yellow fever,
meningitis, schistosomiasis, etc.) alongside common primary-care
presentations and NCDs, rather than a generic Western-leaning list.
"""

_NAMED_SYMPTOMS = [
    "fever", "cough", "fatigue", "headache", "sore_throat", "shortness_of_breath",
    "nausea", "vomiting", "diarrhea", "chest_pain", "abdominal_pain", "joint_pain",
    "rash", "dizziness", "chills", "sneezing", "runny_nose", "muscle_ache",
    "loss_of_appetite", "weight_loss", "night_sweats", "palpitations", "swelling",
    "blurred_vision", "ear_pain", "back_pain", "constipation", "heartburn",
    "wheezing", "confusion", "anxiety", "insomnia", "itching", "dry_mouth",
    "frequent_urination", "blood_in_urine", "jaundice", "numbness", "tremor", "seizure",
    # Added for malaria/cholera/typhoid/meningitis/dengue/yellow-fever coverage.
    "watery_diarrhea", "abdominal_cramps", "neck_stiffness", "sensitivity_to_light",
    "bleeding_gums", "reduced_urination", "sweating_episodes", "bloody_stool",
    "skin_ulcer", "swollen_lymph_nodes",
]
_PADDING_SYMPTOMS = [f"symptom_{i:03d}" for i in range(len(_NAMED_SYMPTOMS) + 1, 129)]

# 128-dim symptom vocabulary (DDXPlus-shaped: fixed-size binary evidence vector).
SYMPTOM_VOCAB = _NAMED_SYMPTOMS + _PADDING_SYMPTOMS
assert len(SYMPTOM_VOCAB) == 128

# Lab tests ClinIQ collects; names match apps/patients/fhir_adapter.py LOINC_CODES.
LAB_VOCAB = ["potassium", "sodium", "glucose", "creatinine", "wbc", "spo2", "hemoglobin", "crp"]

GENDERS = ["MALE", "FEMALE", "OTHER"]

AGE_BUCKETS = [
    ("child", 0, 18),
    ("young_adult", 19, 40),
    ("middle_age", 41, 65),
    ("senior", 66, 130),
]


def age_bucket(age: int) -> str:
    for name, low, high in AGE_BUCKETS:
        if low <= age <= high:
            return name
    return AGE_BUCKETS[-1][0]


# 49 disease classes (multi-class target), each with an ICD-10 code.
# Roughly: 23 endemic/infectious diseases relevant across Sub-Saharan Africa,
# 17 common primary-care presentations, 9 NCDs.
DISEASES = [
    # -- Endemic / infectious --
    ("Malaria", "B54"),
    ("Cholera", "A00"),
    ("Typhoid fever", "A01.0"),
    ("Dengue fever", "A90"),
    ("Yellow fever", "A95"),
    ("Measles", "B05"),
    ("Bacterial meningitis", "G00"),
    ("Tuberculosis", "A15"),
    ("Schistosomiasis", "B65"),
    ("Hepatitis A", "B15"),
    ("Hepatitis B", "B16"),
    ("Lymphatic filariasis", "B74"),
    ("Shigellosis", "A03"),
    ("HIV-related opportunistic illness", "B20"),
    ("Severe acute malnutrition", "E43"),
    ("Sickle cell crisis", "D57.0"),
    ("Rabies", "A82"),
    ("Leptospirosis", "A27"),
    ("Brucellosis", "A23"),
    ("Onchocerciasis", "B73"),
    ("Whooping cough", "A37"),
    ("Chickenpox", "B01"),
    ("Herpes zoster", "B02"),
    # -- Common primary-care presentations --
    ("Influenza", "J10"),
    ("Common cold", "J00"),
    ("Pneumonia", "J18"),
    ("Bronchitis", "J20"),
    ("Asthma", "J45"),
    ("Urinary tract infection", "N39"),
    ("Gastroenteritis", "A09"),
    ("Migraine", "G43"),
    ("Tension headache", "G44"),
    ("Acute sinusitis", "J01"),
    ("Pharyngitis", "J02"),
    ("Otitis media", "H66"),
    ("Conjunctivitis", "H10"),
    ("Allergic rhinitis", "J30"),
    ("Anemia", "D64"),
    ("Appendicitis", "K35"),
    ("Cellulitis", "L03"),
    # -- NCDs --
    ("Hypertension", "I10"),
    ("Type 2 diabetes mellitus", "E11"),
    ("Type 1 diabetes mellitus", "E10"),
    ("Hypothyroidism", "E03"),
    ("Hyperthyroidism", "E05"),
    ("COPD exacerbation", "J44"),
    ("Depression", "F32"),
    ("Generalized anxiety disorder", "F41.1"),
    ("Osteoarthritis", "M19"),
]
assert len(DISEASES) == 49

DISEASE_LABELS = [label for label, _ in DISEASES]
DISEASE_ICD10 = dict(DISEASES)

# Diseases that can deteriorate rapidly (hours, not days) -- used by
# apps/clinical/triage.py in the Django backend to drive the patient-facing
# urgency banner. Kept here so the label strings stay in sync with DISEASES.
DANGEROUS_DISEASES = {
    "Cholera", "Malaria", "Bacterial meningitis", "Yellow fever",
    "Typhoid fever", "Dengue fever", "Rabies", "Severe acute malnutrition",
    "Sickle cell crisis", "Appendicitis",
}
