from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

# ---------- Lab results ----------
class LabResultBase(BaseModel):
    glucose: float | None = Field(default=None, ge=0, le=1000)  # mg/dL
    fasting: bool = False
    cholesterol: float | None = Field(default=None, ge=0, le=1000)  # mg/dL
    hemoglobin: float | None = Field(default=None, ge=0, le=30)  # g/dL
    systolic_bp: int | None = Field(default=None, ge=40, le=300)  # mmHg
    diastolic_bp: int | None = Field(default=None, ge=20, le=200)  # mmHg


class LabResultCreate(LabResultBase):
    pass


class LabResultRead(LabResultBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    taken_at: datetime


# ---------- Patients ----------
class PatientBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=0, le=120)
    sex: Literal["male", "female"]


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    age: int | None = Field(default=None, ge=0, le=120)
    sex: Literal["male", "female"] | None = None


class PatientRead(PatientBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime

class PatientWithResults(PatientRead):
    lab_results: list[LabResultRead] = []