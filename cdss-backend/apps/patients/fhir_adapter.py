"""
Builds and validates FHIR R4 resources (Patient, Observation, Condition)
from ClinIQ's internal models, using the `fhir.resources` library so every
resource is validated against the FHIR R4B schema before being served.
"""
from fhir.resources.R4B.codeableconcept import CodeableConcept
from fhir.resources.R4B.coding import Coding
from fhir.resources.R4B.condition import Condition
from fhir.resources.R4B.humanname import HumanName
from fhir.resources.R4B.observation import Observation
from fhir.resources.R4B.patient import Patient as FHIRPatient
from fhir.resources.R4B.quantity import Quantity
from fhir.resources.R4B.reference import Reference

GENDER_MAP = {"MALE": "male", "FEMALE": "female", "OTHER": "other"}

# LOINC codes for the lab tests ClinIQ collects (extend as new labs are added).
LOINC_CODES = {
    "potassium": ("2823-3", "Potassium [Moles/volume] in Serum or Plasma"),
    "sodium": ("2951-2", "Sodium [Moles/volume] in Serum or Plasma"),
    "glucose": ("2345-7", "Glucose [Mass/volume] in Serum or Plasma"),
    "creatinine": ("2160-0", "Creatinine [Mass/volume] in Serum or Plasma"),
    "wbc": ("6690-2", "Leukocytes [#/volume] in Blood"),
    "spo2": ("59408-5", "Oxygen saturation in Arterial blood by Pulse oximetry"),
    "hemoglobin": ("718-7", "Hemoglobin [Mass/volume] in Blood"),
    "crp": ("1988-5", "C reactive protein [Mass/volume] in Serum or Plasma"),
}

# SNOMED CT codes for common ClinIQ disease labels; diseases not listed here
# still get a valid Condition resource, coded with ICD-10 only.
SNOMED_CODES = {
    "Influenza": "6142004",
    "Common cold": "82272006",
    "Pneumonia": "233604007",
    "Bronchitis": "32398004",
    "Asthma": "195967001",
    "Urinary tract infection": "68566005",
    "Gastroenteritis": "25374005",
    "Migraine": "37796009",
    "Hypertension": "38341003",
    "Type 2 diabetes mellitus": "44054006",
    "Malaria": "61462000",
    "Cholera": "63650001",
    "Typhoid fever": "4834000",
    "Dengue fever": "38362002",
    "Yellow fever": "16541001",
    "Bacterial meningitis": "23502006",
    "Tuberculosis": "56717001",
    "Schistosomiasis": "266153006",
    "Hepatitis A": "40468003",
    "Hepatitis B": "66071002",
}


def build_patient_resource(patient):
    resource = FHIRPatient(
        id=str(patient.id),
        name=[HumanName(text=patient.full_name)],
        gender=GENDER_MAP.get(patient.gender, "unknown"),
        birthDate=patient.date_of_birth.isoformat(),
    )
    return resource


def build_observation_resources(patient):
    record = patient.clinical_records.order_by("-consultation_date").first()
    if record is None:
        return []

    resources = []
    for lab_name, value in record.lab_values.items():
        loinc = LOINC_CODES.get(lab_name)
        code = CodeableConcept(
            coding=[
                Coding(
                    system="http://loinc.org",
                    code=loinc[0] if loinc else "unknown",
                    display=loinc[1] if loinc else lab_name,
                )
            ],
            text=lab_name,
        )
        try:
            numeric_value = float(value)
            value_quantity = Quantity(value=numeric_value)
        except (TypeError, ValueError):
            value_quantity = None

        resource = Observation(
            id=f"{record.id}-{lab_name}",
            status="final",
            code=code,
            subject=Reference(reference=f"Patient/{patient.id}"),
            effectiveDateTime=record.consultation_date.isoformat(),
            valueQuantity=value_quantity,
        )
        resources.append(resource)
    return resources


def build_condition_resource(patient):
    record = patient.clinical_records.order_by("-consultation_date").first()
    if record is None:
        return None
    top_diagnosis = record.diagnoses.order_by("rank").first()
    if top_diagnosis is None:
        return None

    codings = [
        Coding(
            system="http://hl7.org/fhir/sid/icd-10",
            code=top_diagnosis.icd10_code,
            display=top_diagnosis.disease_label,
        )
    ]
    snomed_code = SNOMED_CODES.get(top_diagnosis.disease_label)
    if snomed_code:
        codings.insert(
            0,
            Coding(
                system="http://snomed.info/sct",
                code=snomed_code,
                display=top_diagnosis.disease_label,
            ),
        )

    resource = Condition(
        id=str(top_diagnosis.id),
        code=CodeableConcept(coding=codings, text=top_diagnosis.disease_label),
        subject=Reference(reference=f"Patient/{patient.id}"),
        recordedDate=record.consultation_date.isoformat(),
    )
    return resource
