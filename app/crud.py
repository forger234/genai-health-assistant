from sqlalchemy import select
from sqlalchemy.orm import Session
from app import models, schemas


# ---------- Patients ----------
def create_patient(db: Session, data: schemas.PatientCreate) -> models.Patient:
    patient = models.Patient(**data.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def get_patient(db: Session, patient_id: int) -> models.Patient | None:
    return db.get(models.Patient, patient_id)


def list_patients(db: Session, skip: int = 0, limit: int = 50) -> list[models.Patient]:
    stmt = select(models.Patient).order_by(models.Patient.id).offset(skip).limit(limit)
    return list(db.scalars(stmt))


def update_patient(
    db: Session, patient: models.Patient, data: schemas.PatientUpdate
) -> models.Patient:
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(patient, field, value)
    db.commit()
    db.refresh(patient)
    return patient


def delete_patient(db: Session, patient: models.Patient) -> None:
    db.delete(patient)
    db.commit()


# ---------- Lab results ----------
def create_lab_result(
    db: Session, patient_id: int, data: schemas.LabResultCreate
) -> models.LabResult:
    result = models.LabResult(patient_id=patient_id, **data.model_dump())
    db.add(result)
    db.commit()
    db.refresh(result)
    return result


def list_lab_results(db: Session, patient_id: int) -> list[models.LabResult]:
    stmt = (
        select(models.LabResult)
        .where(models.LabResult.patient_id == patient_id)
        .order_by(models.LabResult.taken_at.desc())
    )
    return list(db.scalars(stmt))