from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session
from app import crud, models, schemas
from app.database import Base, engine, get_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="GenAI Health Assistant API", version="0.1.0", lifespan=lifespan)


def get_patient_or_404(patient_id: int, db: Session = Depends(get_db)) -> models.Patient:
    patient = crud.get_patient(db, patient_id)
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    return patient


@app.get("/health")
def health_check():
    return {"status": "ok"}


# ---------- Patients ----------
@app.post("/patients", response_model=schemas.PatientRead, status_code=status.HTTP_201_CREATED)
def create_patient(data: schemas.PatientCreate, db: Session = Depends(get_db)):
    return crud.create_patient(db, data)


@app.get("/patients", response_model=list[schemas.PatientRead])
def list_patients(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return crud.list_patients(db, skip, limit)


@app.get("/patients/{patient_id}", response_model=schemas.PatientWithResults)
def read_patient(patient: models.Patient = Depends(get_patient_or_404)):
    return patient


@app.patch("/patients/{patient_id}", response_model=schemas.PatientRead)
def update_patient(
    data: schemas.PatientUpdate,
    patient: models.Patient = Depends(get_patient_or_404),
    db: Session = Depends(get_db),
):
    return crud.update_patient(db, patient, data)


@app.delete("/patients/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient: models.Patient = Depends(get_patient_or_404),
    db: Session = Depends(get_db),
):
    crud.delete_patient(db, patient)


# ---------- Lab results ----------
@app.post(
    "/patients/{patient_id}/lab-results",
    response_model=schemas.LabResultRead,
    status_code=status.HTTP_201_CREATED,
)
def add_lab_result(
    data: schemas.LabResultCreate,
    patient: models.Patient = Depends(get_patient_or_404),
    db: Session = Depends(get_db),
):
    return crud.create_lab_result(db, patient.id, data)


@app.get("/patients/{patient_id}/lab-results", response_model=list[schemas.LabResultRead])
def list_lab_results(
    patient: models.Patient = Depends(get_patient_or_404),
    db: Session = Depends(get_db),
):
    return crud.list_lab_results(db, patient.id)