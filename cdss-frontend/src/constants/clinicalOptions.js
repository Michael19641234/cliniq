// Mirrors the named symptoms in cdss-ml/common/vocab.py so multi-select
// values line up with what the ML service's preprocessor recognizes.
export const SYMPTOM_OPTIONS = [
  "fever", "cough", "fatigue", "headache", "sore_throat", "shortness_of_breath",
  "nausea", "vomiting", "diarrhea", "chest_pain", "abdominal_pain", "joint_pain",
  "rash", "dizziness", "chills", "sneezing", "runny_nose", "muscle_ache",
  "loss_of_appetite", "weight_loss", "night_sweats", "palpitations", "swelling",
  "blurred_vision", "ear_pain", "back_pain", "constipation", "heartburn",
  "wheezing", "confusion", "anxiety", "insomnia", "itching", "dry_mouth",
  "frequent_urination", "blood_in_urine", "jaundice", "numbness", "tremor", "seizure",
  "watery_diarrhea", "abdominal_cramps", "neck_stiffness", "sensitivity_to_light",
  "bleeding_gums", "reduced_urination", "sweating_episodes", "bloody_stool",
  "skin_ulcer", "swollen_lymph_nodes",
];

// Symptoms a patient can plausibly self-report without a clinician (kept as
// the same list for now -- everything above is patient-observable).
export const SELF_CHECK_SYMPTOM_OPTIONS = SYMPTOM_OPTIONS;

// Mirrors LAB_VOCAB in cdss-ml/common/vocab.py / LOINC_CODES in fhir_adapter.py.
export const LAB_OPTIONS = [
  { key: "potassium", label: "Potassium", unit: "mmol/L" },
  { key: "sodium", label: "Sodium", unit: "mmol/L" },
  { key: "glucose", label: "Glucose", unit: "mg/dL" },
  { key: "creatinine", label: "Creatinine", unit: "mg/dL" },
  { key: "wbc", label: "WBC", unit: "10^3/uL" },
  { key: "spo2", label: "SpO2", unit: "%" },
  { key: "hemoglobin", label: "Hemoglobin", unit: "g/dL" },
  { key: "crp", label: "CRP", unit: "mg/L" },
];

export const VITAL_SIGN_OPTIONS = [
  { key: "temp_c", label: "Temperature", unit: "°C" },
  { key: "heart_rate", label: "Heart rate", unit: "bpm" },
  { key: "resp_rate", label: "Respiratory rate", unit: "breaths/min" },
  { key: "bp_systolic", label: "BP systolic", unit: "mmHg" },
  { key: "bp_diastolic", label: "BP diastolic", unit: "mmHg" },
];
