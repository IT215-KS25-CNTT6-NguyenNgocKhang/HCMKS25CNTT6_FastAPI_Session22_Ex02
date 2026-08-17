from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

Role = Literal["doctor", "pharmacist"]


class MedicalRegister(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=72)
    role: Role


class MedicalLogin(BaseModel):
    username: str
    password: str


class MedicalStaffResponse(BaseModel):
    id: int
    username: str
    role: Role

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PrescriptionCreate(BaseModel):
    patient_name: str = Field(min_length=1, max_length=150)
    medicine: str = Field(min_length=1, max_length=255)
    instructions: str = Field(min_length=1, max_length=500)


class PrescriptionResponse(PrescriptionCreate):
    id: int
    created_by: str
    created_at: datetime

    class Config:
        from_attributes = True
