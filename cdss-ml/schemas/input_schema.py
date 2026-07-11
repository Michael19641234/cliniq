from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class ClinicalInputSchema(BaseModel):
    symptoms: List[str] = Field(default_factory=list, description="Symptom names present for this patient.")
    lab_values: Dict[str, Optional[float]] = Field(default_factory=dict)
    vital_signs: Dict[str, Optional[float]] = Field(default_factory=dict)
    age: int = Field(ge=0, le=130)
    gender: str
    chronic_flags: List[str] = Field(default_factory=list, description="Patient's chronic condition names.")
