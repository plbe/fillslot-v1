from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timedelta, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session, joinedload

from app.models.appointment import Appointment, AppointmentStatus


@dataclass
class DashboardMetrics:
    appointments_today: int
    confirmed_today: int
    unconfirmed_upcoming: int
    cancelled_count: int
    open_slots_count: int
    rebooked_count: int
    no_show_rate: float
    confirmation_rate: float


@dataclass
class DashboardTodaySummary:
    appointments_today: list[dict[str, Any]]
    open_slots: list[dict[str, Any]]
    unconfirmed_upcoming: list[dict[str, Any]]


def get_dashboard_metrics(db: Session, practice_id: UUID, now_utc: datetime | None = None) -> DashboardMetrics:
    now = now_utc or datetime.now(timezone.utc)
    start_today, end_today = _day_bounds_utc(now)

    appointments_today = _count(
        db,
        practice_id,
        and_(Appointment.start_time >= start_today, Appointment.start_time < end_today),
    )
    confirmed_today = _count(
        db,
        practice_id,
        and_(Appointment.start_time >= start_today, Appointment.start_time < end_today, Appointment.status == AppointmentStatus.confirmed),
    )
    unconfirmed_upcoming = _count(
        db,
        practice_id,
        and_(
            Appointment.start_time > now,
            Appointment.status.in_([AppointmentStatus.scheduled, AppointmentStatus.reminder_sent]),
        ),
    )

    cancelled_count = _count(db, practice_id, Appointment.status == AppointmentStatus.cancelled)
    open_slots_count = _count(db, practice_id, Appointment.status == AppointmentStatus.open_slot)
    rebooked_count = _count(db, practice_id, Appointment.status == AppointmentStatus.rebooked)

    no_show_count = _count(db, practice_id, Appointment.status == AppointmentStatus.no_show)
    completed_count = _count(
        db,
        practice_id,
        Appointment.status.in_([AppointmentStatus.confirmed, AppointmentStatus.rebooked, AppointmentStatus.no_show]),
    )

    confirmed_like_count = _count(
        db,
        practice_id,
        Appointment.status.in_([AppointmentStatus.confirmed, AppointmentStatus.rebooked]),
    )
    actionable_total = _count(
        db,
        practice_id,
        Appointment.status.in_(
            [
                AppointmentStatus.scheduled,
                AppointmentStatus.reminder_sent,
                AppointmentStatus.confirmed,
                AppointmentStatus.rebooked,
                AppointmentStatus.no_show,
            ]
        ),
    )

    no_show_rate = _safe_rate(no_show_count, completed_count)
    confirmation_rate = _safe_rate(confirmed_like_count, actionable_total)

    return DashboardMetrics(
        appointments_today=appointments_today,
        confirmed_today=confirmed_today,
        unconfirmed_upcoming=unconfirmed_upcoming,
        cancelled_count=cancelled_count,
        open_slots_count=open_slots_count,
        rebooked_count=rebooked_count,
        no_show_rate=no_show_rate,
        confirmation_rate=confirmation_rate,
    )


def get_dashboard_today(db: Session, practice_id: UUID, now_utc: datetime | None = None) -> DashboardTodaySummary:
    now = now_utc or datetime.now(timezone.utc)
    start_today, end_today = _day_bounds_utc(now)

    base_query = (
        select(Appointment)
        .options(
            joinedload(Appointment.patient),
            joinedload(Appointment.provider),
            joinedload(Appointment.location),
        )
        .where(Appointment.practice_id == practice_id)
    )

    today_items = list(
        db.scalars(
            base_query.where(Appointment.start_time >= start_today, Appointment.start_time < end_today).order_by(
                Appointment.start_time.asc()
            )
        ).all()
    )

    open_slots = list(
        db.scalars(
            base_query.where(Appointment.status == AppointmentStatus.open_slot).order_by(Appointment.start_time.asc())
        ).all()
    )

    unconfirmed = list(
        db.scalars(
            base_query.where(
                Appointment.start_time > now,
                Appointment.status.in_([AppointmentStatus.scheduled, AppointmentStatus.reminder_sent]),
            )
            .order_by(Appointment.start_time.asc())
            .limit(50)
        ).all()
    )

    return DashboardTodaySummary(
        appointments_today=[_serialize_appointment(item) for item in today_items],
        open_slots=[_serialize_appointment(item) for item in open_slots],
        unconfirmed_upcoming=[_serialize_appointment(item) for item in unconfirmed],
    )


def _count(db: Session, practice_id: UUID, *conditions) -> int:
    stmt = select(func.count(Appointment.id)).where(Appointment.practice_id == practice_id, *conditions)
    return int(db.scalar(stmt) or 0)


def _safe_rate(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        return 0.0
    return round((numerator / denominator) * 100.0, 2)


def _day_bounds_utc(value: datetime) -> tuple[datetime, datetime]:
    start = datetime.combine(value.date(), time(0, 0, 0), tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    return start, end


def _serialize_appointment(item: Appointment) -> dict[str, Any]:
    patient_name = None
    if item.patient is not None:
        patient_name = " ".join(part for part in [item.patient.first_name, item.patient.last_name] if part).strip() or None

    return {
        "id": str(item.id),
        "patient_id": str(item.patient_id),
        "patient_name": patient_name,
        "appointment_type": item.appointment_type,
        "start_time": item.start_time,
        "end_time": item.end_time,
        "status": item.status.value,
        "provider_id": str(item.provider_id) if item.provider_id else None,
        "provider_name": item.provider.name if item.provider is not None else None,
        "location_id": str(item.location_id) if item.location_id else None,
        "location_name": item.location.name if item.location is not None else None,
    }
