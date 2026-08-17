from fastapi import FastAPI

from app.db.database import Base, engine
from app.models.medical_staff import MedicalStaff
from app.models.prescription import Prescription
from app.routers.medical import router_medical

app = FastAPI(title="MedCare E-Prescription API")

# Creates only the new medical_staff and prescriptions tables if they do not exist.
Base.metadata.create_all(bind=engine)

app.include_router(router_medical)


@app.get("/")
def root():
    return {"message": "MedCare E-Prescription API is running"}
