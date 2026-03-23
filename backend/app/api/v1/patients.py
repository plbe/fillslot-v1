from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_practice_id
from app.core.database import get_db
from app.services.patient_privacy_service import anonymize_patient, get_patient_export

router = APIRouter()


@router.get("/{patient_id}/export")
def export_patient_data(
    patient_id: str,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        patient_uuid = UUID(patient_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid patient_id")

    payload = get_patient_export(db=db, practice_id=practice_id, patient_id=patient_uuid)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    return payload


@router.delete("/{patient_id}")
def anonymize_patient_data(
    patient_id: str,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        patient_uuid = UUID(patient_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid patient_id")

    ok = anonymize_patient(db=db, practice_id=practice_id, patient_id=patient_uuid)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    return {"message": "Patient anonymized"}
