from __future__ import annotations

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_practice_id
from app.core.database import get_db
from app.models.appointment import Appointment, AppointmentStatus
from app.models.location import Location
from app.models.provider import Provider
from app.services.audit_service import write_audit_log

router = APIRouter()


class AppointmentUpdateRequest(BaseModel):
    appointment_type: str | None = Field(default=None, min_length=1, max_length=255)
    start_time: datetime | None = None
    end_time: datetime | None = None
    provider_id: UUID | None = None
    location_id: UUID | None = None
    notes: str | None = None


@router.get("")
def list_appointments(
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    status_filter: AppointmentStatus | None = Query(default=None, alias="status"),
    appointment_type: str | None = Query(default=None),
    provider_id: UUID | None = Query(default=None),
    limit: int = Query(default=200, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    stmt = (
        select(Appointment)
        .options(joinedload(Appointment.patient), joinedload(Appointment.provider), joinedload(Appointment.location))
        .where(Appointment.practice_id == practice_id)
    )

    if date_from is not None:
        stmt = stmt.where(Appointment.start_time >= date_from)
    if date_to is not None:
        stmt = stmt.where(Appointment.start_time <= date_to)
    if status_filter is not None:
        stmt = stmt.where(Appointment.status == status_filter)
    if appointment_type:
        stmt = stmt.where(Appointment.appointment_type == appointment_type)
    if provider_id is not None:
        stmt = stmt.where(Appointment.provider_id == provider_id)

    appointments = list(db.scalars(stmt.order_by(Appointment.start_time.asc()).limit(limit).offset(offset)).all())

    return {"items": [_serialize_appointment(item) for item in appointments]}


@router.get("/{appointment_id}")
def get_appointment(appointment_id: str, practice_id: UUID = Depends(get_current_practice_id), db: Session = Depends(get_db)) -> dict:
    appointment = _get_practice_appointment(db=db, practice_id=practice_id, appointment_id=appointment_id, with_details=True)
    return _serialize_appointment(appointment)


@router.patch("/{appointment_id}")
def update_appointment(
    appointment_id: str,
    payload: AppointmentUpdateRequest,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    appointment = _get_practice_appointment(db=db, practice_id=practice_id, appointment_id=appointment_id)

    changes = payload.model_dump(exclude_unset=True)
    if "start_time" in changes and "end_time" not in changes and appointment.end_time <= changes["start_time"]:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="end_time must be greater than start_time")
    if "end_time" in changes and "start_time" not in changes and changes["end_time"] <= appointment.start_time:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="end_time must be greater than start_time")
    if "start_time" in changes and "end_time" in changes and changes["end_time"] <= changes["start_time"]:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="end_time must be greater than start_time")

    if "provider_id" in changes and changes["provider_id"] is not None:
        provider = db.scalar(
            select(Provider).where(Provider.id == changes["provider_id"], Provider.practice_id == practice_id)
        )
        if provider is None:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="provider_id is invalid for this practice")

    if "location_id" in changes and changes["location_id"] is not None:
        location = db.scalar(
            select(Location).where(Location.id == changes["location_id"], Location.practice_id == practice_id)
        )
        if location is None:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="location_id is invalid for this practice")

    if "appointment_type" in changes:
        normalized_type = changes["appointment_type"].strip()
        if not normalized_type:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="appointment_type is required")
        appointment.appointment_type = normalized_type
    if "start_time" in changes:
        appointment.start_time = changes["start_time"]
    if "end_time" in changes:
        appointment.end_time = changes["end_time"]
    if "provider_id" in changes:
        appointment.provider_id = changes["provider_id"]
    if "location_id" in changes:
        appointment.location_id = changes["location_id"]
    if "notes" in changes:
        appointment.notes = changes["notes"]

    db.add(appointment)
    db.commit()

    appointment = _get_practice_appointment(db=db, practice_id=practice_id, appointment_id=appointment_id, with_details=True)
    return _serialize_appointment(appointment)


@router.post("/{appointment_id}/mark-no-show")
def mark_no_show(
    appointment_id: str,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    appointment = _get_practice_appointment(db=db, practice_id=practice_id, appointment_id=appointment_id)

    appointment.status = AppointmentStatus.no_show
    write_audit_log(
        db,
        practice_id=appointment.practice_id,
        entity_type="appointment",
        entity_id=appointment.id,
        action="appointment_marked_no_show",
        metadata_json={"source": "api"},
    )

    db.commit()
    db.refresh(appointment)

    return {
        "appointment_id": str(appointment.id),
        "status": appointment.status.value,
    }


@router.post("/{appointment_id}/open-slot")
def open_slot(
    appointment_id: str,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    appointment = _get_practice_appointment(db=db, practice_id=practice_id, appointment_id=appointment_id)

    appointment.status = AppointmentStatus.open_slot
    write_audit_log(
        db,
        practice_id=appointment.practice_id,
        entity_type="appointment",
        entity_id=appointment.id,
        action="open_slot_created",
        metadata_json={"source": "api"},
    )

    db.commit()
    db.refresh(appointment)

    offer_generation_triggered = _trigger_offer_generation(appointment.id)
    if not offer_generation_triggered:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Offer generation queue is currently unavailable",
        )

    return {
        "appointment_id": str(appointment.id),
        "status": appointment.status.value,
        "offer_generation_triggered": offer_generation_triggered,
    }


def _get_practice_appointment(
    db: Session,
    practice_id: UUID,
    appointment_id: str,
    *,
    with_details: bool = False,
) -> Appointment:
    try:
        appointment_uuid = UUID(appointment_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid appointment_id")

    stmt = select(Appointment).where(
        Appointment.id == appointment_uuid,
        Appointment.practice_id == practice_id,
    )
    if with_details:
        stmt = stmt.options(joinedload(Appointment.patient), joinedload(Appointment.provider), joinedload(Appointment.location))

    appointment = db.scalar(stmt)
    if appointment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")

    return appointment


def _serialize_appointment(appointment: Appointment) -> dict:
    patient_name = None
    if appointment.patient is not None:
        patient_name = " ".join(
            part for part in [appointment.patient.first_name, appointment.patient.last_name] if part
        ).strip() or None

    return {
        "id": str(appointment.id),
        "practice_id": str(appointment.practice_id),
        "patient_id": str(appointment.patient_id),
        "patient_name": patient_name,
        "appointment_type": appointment.appointment_type,
        "start_time": appointment.start_time,
        "end_time": appointment.end_time,
        "status": appointment.status.value,
        "source": appointment.source,
        "notes": appointment.notes,
        "provider_id": str(appointment.provider_id) if appointment.provider_id else None,
        "provider_name": appointment.provider.name if appointment.provider is not None else None,
        "location_id": str(appointment.location_id) if appointment.location_id else None,
        "location_name": appointment.location.name if appointment.location is not None else None,
        "created_at": appointment.created_at,
        "updated_at": appointment.updated_at,
    }


def _trigger_offer_generation(appointment_id: UUID) -> bool:
    from app.tasks.dispatch import enqueue_offer_generation

    return enqueue_offer_generation(appointment_id)
