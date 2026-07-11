from services.inference_service import ModelBundle

DEFAULT_TREATMENT = "Refer to clinical guidelines for this condition; correlate with full clinical picture before treatment."


def get_treatment(bundle: ModelBundle, disease_label: str) -> str:
    return bundle.treatment_pathways.get(disease_label, DEFAULT_TREATMENT)
