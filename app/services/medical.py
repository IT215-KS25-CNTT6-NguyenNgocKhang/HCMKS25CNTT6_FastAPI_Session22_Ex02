from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.medical_staff import MedicalStaff
from app.schemas.medical import MedicalLogin, MedicalRegister


def register_staff(db: Session, data: MedicalRegister) -> MedicalStaff:
    existing = db.query(MedicalStaff).filter(MedicalStaff.username == data.username).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists",
        )

    staff = MedicalStaff(
        username=data.username,
        hashed_password=hash_password(data.password),
        role=data.role,
    )
    db.add(staff)
    db.commit()
    db.refresh(staff)
    return staff


def login_staff(db: Session, data: MedicalLogin) -> dict[str, str]:
    staff = db.query(MedicalStaff).filter(MedicalStaff.username == data.username).first()
    if not staff or not verify_password(data.password, staff.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Thong tin dang nhap khong chinh xac",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "access_token": create_access_token(staff.username, staff.role),
        "token_type": "bearer",
    }
