from __future__ import annotations

from dataclasses import dataclass
from datetime import time
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.location import Location
from app.models.patient import Patient
from app.models.provider import Provider
from app.models.waitlist import WaitlistEntry


class WaitlistValidationError(Exception):
    pass


@dataclass
class WaitlistPayload:
    patient_id: UUID
    appointment_type: str
    preferred_weekdays: list[str] | None = None
    preferred_time_from: time | None = None
    preferred_time_to: time | None = None
    provider_id: UUID | None = None
    location_id: UUID | None = None
    active: bool = True


def list_waitlist_entries(db: Session, practice_id: UUID, *, limit: int = 200, offset: int = 0) -> list[WaitlistEntry]:
    stmt = (
        select(WaitlistEntry)
        .options(joinedload(WaitlistEntry.patient), joinedload(WaitlistEntry.provider), joinedload(WaitlistEntry.location))
        .where(WaitlistEntry.practice_id == practice_id)
        .order_by(WaitlistEntry.created_at.asc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(stmt).all())


def get_waitlist_entry(db: Session, practice_id: UUID, waitlist_id: UUID) -> WaitlistEntry | None:
    stmt = (
        select(WaitlistEntry)
        .options(joinedload(WaitlistEntry.patient), joinedload(WaitlistEntry.provider), joinedload(WaitlistEntry.location))
        .where(WaitlistEntry.practice_id == practice_id, WaitlistEntry.id == waitlist_id)
    )
    return db.scalar(stmt)


def create_waitlist_entry(db: Session, practice_id: UUID, payload: WaitlistPayload) -> WaitlistEntry:
    _validate_payload_refs(db=db, practice_id=practice_id, payload=payload)

    entry = WaitlistEntry(
        practice_id=practice_id,
        patient_id=payload.patient_id,
        appointment_type=payload.appointment_type.strip(),
        preferred_weekdays=payload.preferred_weekdays,
        preferred_time_from=payload.preferred_time_from,
        preferred_time_to=payload.preferred_time_to,
        provider_id=payload.provider_id,
        location_id=payload.location_id,
        active=payload.active,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return get_waitlist_entry(db=db, practice_id=practice_id, waitlist_id=entry.id) or entry


def update_waitlist_entry(db: Session, practice_id: UUID, waitlist_id: UUID, payload: dict) -> WaitlistEntry | None:
    entry = get_waitlist_entry(db=db, practice_id=practice_id, waitlist_id=waitlist_id)
    if entry is None:
        return None

    candidate_payload = WaitlistPayload(
        patient_id=payload.get("patient_id", entry.patient_id),
        appointment_type=payload.get("appointment_type", entry.appointment_type),
        preferred_weekdays=payload.get("preferred_weekdays", entry.preferred_weekdays),
        preferred_time_from=payload.get("preferred_time_from", entry.preferred_time_from),
        preferred_time_to=payload.get("preferred_time_to", entry.preferred_time_to),
        provider_id=payload.get("provider_id", entry.provider_id),
        location_id=payload.get("location_id", entry.location_id),
        active=payload.get("active", entry.active),
    )
    _validate_payload_refs(db=db, practice_id=practice_id, payload=candidate_payload)

    if "patient_id" in payload:
        entry.patient_id = payload["patient_id"]
    if "appointment_type" in payload:
        entry.appointment_type = payload["appointment_type"].strip()
    if "preferred_weekdays" in payload:
        entry.preferred_weekdays = payload["preferred_weekdays"]
    if "preferred_time_from" in payload:
        entry.preferred_time_from = payload["preferred_time_from"]
    if "preferred_time_to" in payload:
        entry.preferred_time_to = payload["preferred_time_to"]
    if "provider_id" in payload:
        entry.provider_id = payload["provider_id"]
    if "location_id" in payload:
        entry.location_id = payload["location_id"]
    if "active" in payload:
        entry.active = payload["active"]

    db.add(entry)
    db.commit()
    db.refresh(entry)
    return get_waitlist_entry(db=db, practice_id=practice_id, waitlist_id=entry.id) or entry


def deactivate_waitlist_entry(db: Session, practice_id: UUID, waitlist_id: UUID) -> WaitlistEntry | None:
    entry = get_waitlist_entry(db=db, practice_id=practice_id, waitlist_id=waitlist_id)
    if entry is None:
        return None

    entry.active = False
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def _validate_payload_refs(db: Session, practice_id: UUID, payload: WaitlistPayload) -> None:
    if not payload.appointment_type.strip():
        raise WaitlistValidationError("appointment_type is required")

    if payload.preferred_time_from and payload.preferred_time_to and payload.preferred_time_from > payload.preferred_time_to:
        raise WaitlistValidationError("preferred_time_from must be <= preferred_time_to")

    patient = db.scalar(select(Patient).where(Patient.id == payload.patient_id, Patient.practice_id == practice_id))
    if patient is None:
        raise WaitlistValidationError("patient_id is invalid for this practice")

    if payload.provider_id is not None:
        provider = db.scalar(select(Provider).where(Provider.id == payload.provider_id, Provider.practice_id == practice_id))
        if provider is None:
            raise WaitlistValidationError("provider_id is invalid for this practice")

    if payload.location_id is not None:
        location = db.scalar(select(Location).where(Location.id == payload.location_id, Location.practice_id == practice_id))
        if location is None:
            raise WaitlistValidationError("location_id is invalid for this practice")
