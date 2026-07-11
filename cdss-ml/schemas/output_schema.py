from typing import List

from pydantic import BaseModel


class SHAPContribution(BaseModel):
    feature: str
    value: float


class DiagnosisItem(BaseModel):
    rank: int
    disease_label: str
    icd10_code: str
    probability: float
    shap_top5: List[SHAPContribution]
    treatment: str


class DiagnosisResponseSchema(BaseModel):
    diagnoses: List[DiagnosisItem]
