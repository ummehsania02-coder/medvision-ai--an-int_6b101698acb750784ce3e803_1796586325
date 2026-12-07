"""Authenticated patient registry CRUD and search endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, require_roles
from app.models.models import Examination, Patient, User
from app.schemas import PatientCreate, PatientOut, PatientUpdate
from app.utils.audit import log_audit_event

router = APIRouter(prefix="/patients", tags=["Patients"])


def _patient_out(patient: Patient, examination_count: int) -> PatientOut:
    result = PatientOut.model_validate(patient)
    result.examination_count = examination_count
    return result


@router.get("", response_model=list[PatientOut])
def list_patients(
    search: str | None = Query(None, description="Search by name, UID, or email"),
    gender: str | None = Query(None),
    blood_group: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Patient, func.count(Examination.id).label("examination_count"))
    query = query.outerjoin(Examination, Examination.patient_id == Patient.id)
    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(Patient.full_name.ilike(term), Patient.patient_uid.ilike(term), Patient.contact_email.ilike(term))
        )
    if gender:
        query = query.filter(Patient.gender == gender)
    if blood_group:
        query = query.filter(Patient.blood_group == blood_group)
    rows = query.group_by(Patient.id).order_by(Patient.created_at.desc()).offset(skip).limit(limit).all()
    return [_patient_out(patient, count) for patient, count in rows]


@router.post("", response_model=PatientOut, status_code=status.HTTP_201_CREATED)
def create_patient(
    req: PatientCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = req.model_dump()
    patient = Patient(
        patient_uid=f"MV-PAT-{uuid.uuid4().hex[:8].upper()}",
        created_by_id=current_user.id,
        **{key: value.strip() if isinstance(value, str) else value for key, value in data.items()},
    )
    db.add(patient)
    db.flush()
    log_audit_event(
        db,
        action="patient_created",
        request=request,
        user=current_user,
        resource_type="Patient",
        resource_id=str(patient.id),
        details={"patient_uid": patient.patient_uid},
    )
    db.commit()
    db.refresh(patient)
    return _patient_out(patient, 0)


def _get_patient_or_404(db: Session, patient_id: int) -> Patient:
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found.")
    return patient


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(
    patient_id: int,
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    patient = _get_patient_or_404(db, patient_id)
    count = db.query(Examination).filter(Examination.patient_id == patient.id).count()
    return _patient_out(patient, count)


@router.put("/{patient_id}", response_model=PatientOut)
def update_patient(
    patient_id: int,
    req: PatientUpdate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    patient = _get_patient_or_404(db, patient_id)
    for field, value in req.model_dump(exclude_unset=True).items():
        if value is None and field not in {"date_of_birth", "age"}:
            continue
        setattr(patient, field, value.strip() if isinstance(value, str) else value)
    log_audit_event(
        db,
        action="patient_updated",
        request=request,
        user=current_user,
        resource_type="Patient",
        resource_id=str(patient.id),
        details={"patient_uid": patient.patient_uid},
    )
    db.commit()
    db.refresh(patient)
    count = db.query(Examination).filter(Examination.patient_id == patient.id).count()
    return _patient_out(patient, count)


@router.delete("/{patient_id}")
def delete_patient(
    patient_id: int,
    request: Request,
    current_user: User = Depends(require_roles(["admin"])),
    db: Session = Depends(get_db),
):
    patient = _get_patient_or_404(db, patient_id)
    patient_uid = patient.patient_uid
    patient_id_text = str(patient.id)
    db.delete(patient)
    log_audit_event(
        db,
        action="patient_deleted",
        request=request,
        user=current_user,
        resource_type="Patient",
        resource_id=patient_id_text,
        details={"patient_uid": patient_uid},
    )
    db.commit()
    return {"message": f"Patient {patient_uid} and associated records successfully deleted."}
