from fastapi import APIRouter, Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.database import get_db
from app.models.prescription import Prescription
from app.schemas.medical import (
    MedicalLogin,
    MedicalRegister,
    MedicalStaffResponse,
    PrescriptionCreate,
    PrescriptionResponse,
    TokenResponse,
)
from app.services.medical import login_staff, register_staff

router_medical = APIRouter(prefix="/api/v1", tags=["MedCare Authentication"])
bearer_scheme = HTTPBearer(auto_error=False)


def current_staff(
    credentials: HTTPAuthorizationCredentials | None = Security(bearer_scheme),
) -> dict[str, str]:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return decode_access_token(credentials.credentials)


@router_medical.post(
    "/medical/register", status_code=status.HTTP_201_CREATED, response_model=MedicalStaffResponse
)
def register(data: MedicalRegister, db: Session = Depends(get_db)):
    return register_staff(db, data)


@router_medical.post("/medical/login", response_model=TokenResponse)
def login(data: MedicalLogin, db: Session = Depends(get_db)):
    return login_staff(db, data)


@router_medical.post("/prescriptions", response_model=PrescriptionResponse)
def create_prescription(
    data: PrescriptionCreate,
    staff: dict[str, str] = Depends(current_staff),
    db: Session = Depends(get_db),
):
    if staff["role"] != "doctor":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    prescription = Prescription(**data.model_dump(), created_by=staff["username"])
    db.add(prescription)
    db.commit()
    db.refresh(prescription)
    return prescription


@router_medical.get("/prescriptions/view", response_model=list[PrescriptionResponse])
def view_prescriptions(
    staff: dict[str, str] = Depends(current_staff),
    db: Session = Depends(get_db),
):
    return db.query(Prescription).order_by(Prescription.created_at.desc()).all()
