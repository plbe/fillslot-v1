from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.appointment import Appointment
from app.models.waitlist import WaitlistEntry


@dataclass
class MatchCandidate:
    waitlist_entry: WaitlistEntry
    provider_exact: bool
    location_exact: bool


def find_matching_waitlist_entries(
    db: Session,
    *,
    appointment: Appointment,
    limit: int = 3,
) -> list[WaitlistEntry]:
    stmt = (
        select(WaitlistEntry)
        .options(joinedload(WaitlistEntry.patient), joinedload(WaitlistEntry.provider), joinedload(WaitlistEntry.location))
        .where(
            WaitlistEntry.practice_id == appointment.practice_id,
            WaitlistEntry.active.is_(True),
            WaitlistEntry.appointment_type == appointment.appointment_type,
        )
    )

    entries = list(db.scalars(stmt).all())
    appointment_weekday = appointment.start_time.weekday()
    appointment_time = appointment.start_time.timetz().replace(tzinfo=None)

    candidates: list[MatchCandidate] = []
    for entry in entries:
        if not _weekday_matches(entry.preferred_weekdays, appointment_weekday):
            continue
        if not _time_matches(entry.preferred_time_from, entry.preferred_time_to, appointment_time):
            continue
        if entry.provider_id is not None and entry.provider_id != appointment.provider_id:
            continue
        if entry.location_id is not None and entry.location_id != appointment.location_id:
            continue

        candidates.append(
            MatchCandidate(
                waitlist_entry=entry,
                provider_exact=entry.provider_id is not None and entry.provider_id == appointment.provider_id,
                location_exact=entry.location_id is not None and entry.location_id == appointment.location_id,
            )
        )

    candidates.sort(
        key=lambda candidate: (
            0 if candidate.provider_exact else 1,
            0 if candidate.location_exact else 1,
            candidate.waitlist_entry.created_at,
        )
    )

    return [candidate.waitlist_entry for candidate in candidates[:limit]]


def _weekday_matches(preferred_weekdays: list[str] | None, appointment_weekday: int) -> bool:
    if not preferred_weekdays:
        return True

    normalized = {_normalize_weekday(value) for value in preferred_weekdays}
    normalized.discard(None)
    if not normalized:
        return True

    return appointment_weekday in normalized


def _normalize_weekday(value: str) -> int | None:
    cleaned = value.strip().lower()
    mapping = {
        "0": 0,
        "mon": 0,
        "monday": 0,
        "montag": 0,
        "1": 1,
        "tue": 1,
        "tues": 1,
        "tuesday": 1,
        "dienstag": 1,
        "2": 2,
        "wed": 2,
        "wednesday": 2,
        "mittwoch": 2,
        "3": 3,
        "thu": 3,
        "thurs": 3,
        "thursday": 3,
        "donnerstag": 3,
        "4": 4,
        "fri": 4,
        "friday": 4,
        "freitag": 4,
        "5": 5,
        "sat": 5,
        "saturday": 5,
        "samstag": 5,
        "6": 6,
        "sun": 6,
        "sunday": 6,
        "sonntag": 6,
    }
    return mapping.get(cleaned)


def _time_matches(preferred_from: time | None, preferred_to: time | None, appointment_time: time) -> bool:
    if preferred_from is not None and appointment_time < preferred_from:
        return False
    if preferred_to is not None and appointment_time > preferred_to:
        return False
    return True
