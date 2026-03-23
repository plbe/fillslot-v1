from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_practice_id
from app.core.database import get_db
from app.schemas.waitlist import WaitlistCreateRequest, WaitlistUpdateRequest
from app.services.waitlist_service import (
    WaitlistPayload,
    WaitlistValidationError,
    create_waitlist_entry,
    deactivate_waitlist_entry,
    get_waitlist_entry,
    list_waitlist_entries,
    update_waitlist_entry,
)

router = APIRouter()


@router.get("")
def list_waitlist(
    limit: int = Query(default=200, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    entries = list_waitlist_entries(db=db, practice_id=practice_id, limit=limit, offset=offset)
    return {"items": [_serialize_entry(entry) for entry in entries]}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_waitlist(
    payload: WaitlistCreateRequest,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        entry = create_waitlist_entry(
            db=db,
            practice_id=practice_id,
            payload=WaitlistPayload(
                patient_id=payload.patient_id,
                appointment_type=payload.appointment_type,
                preferred_weekdays=payload.preferred_weekdays,
                preferred_time_from=payload.preferred_time_from,
                preferred_time_to=payload.preferred_time_to,
                provider_id=payload.provider_id,
                location_id=payload.location_id,
                active=payload.active,
            ),
        )
    except WaitlistValidationError as err:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(err))

    return _serialize_entry(entry)


@router.get("/{waitlist_id}")
def get_waitlist(waitlist_id: str, practice_id: UUID = Depends(get_current_practice_id), db: Session = Depends(get_db)) -> dict:
    try:
        waitlist_uuid = UUID(waitlist_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid waitlist_id")

    entry = get_waitlist_entry(db=db, practice_id=practice_id, waitlist_id=waitlist_uuid)
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Waitlist entry not found")
    return _serialize_entry(entry)


@router.patch("/{waitlist_id}")
def update_waitlist(
    waitlist_id: str,
    payload: WaitlistUpdateRequest,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        waitlist_uuid = UUID(waitlist_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid waitlist_id")

    try:
        entry = update_waitlist_entry(
            db=db,
            practice_id=practice_id,
            waitlist_id=waitlist_uuid,
            payload=payload.model_dump(exclude_unset=True),
        )
    except WaitlistValidationError as err:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(err))

    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Waitlist entry not found")
    return _serialize_entry(entry)


@router.delete("/{waitlist_id}")
def delete_waitlist(waitlist_id: str, practice_id: UUID = Depends(get_current_practice_id), db: Session = Depends(get_db)) -> dict:
    try:
        waitlist_uuid = UUID(waitlist_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid waitlist_id")

    entry = deactivate_waitlist_entry(db=db, practice_id=practice_id, waitlist_id=waitlist_uuid)
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Waitlist entry not found")

    return {
        "id": str(entry.id),
        "active": entry.active,
        "message": "Waitlist entry deactivated",
    }


def _serialize_entry(entry) -> dict:
    patient = entry.patient
    provider = entry.provider
    location = entry.location

    patient_name = None
    if patient is not None:
        patient_name = " ".join(part for part in [patient.first_name, patient.last_name] if part).strip() or None

    return {
        "id": str(entry.id),
        "practice_id": str(entry.practice_id),
        "patient_id": str(entry.patient_id),
        "patient_name": patient_name,
        "appointment_type": entry.appointment_type,
        "preferred_weekdays": entry.preferred_weekdays,
        "preferred_time_from": entry.preferred_time_from,
        "preferred_time_to": entry.preferred_time_to,
        "provider_id": str(entry.provider_id) if entry.provider_id else None,
        "provider_name": provider.name if provider is not None else None,
        "location_id": str(entry.location_id) if entry.location_id else None,
        "location_name": location.name if location is not None else None,
        "active": entry.active,
        "created_at": entry.created_at,
        "updated_at": entry.updated_at,
    }
