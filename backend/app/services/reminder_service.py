from __future__ import annotations

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.appointment import Appointment, AppointmentStatus
from app.models.reminder import Reminder, ReminderDeliveryStatus, ReminderResponseStatus
from app.services.audit_service import write_audit_log
from app.services.email_service import send_reminder_email


@dataclass
class DueReminderRunResult:
    processed: int
    sent: int
    failed: int


@dataclass
class PublicRsvpView:
    token: str
    practice_name: str
    appointment_id: UUID
    appointment_type: str
    appointment_start: datetime
    appointment_end: datetime
    appointment_status: str
    reminder_delivery_status: str
    reminder_response_status: str


@dataclass
class PublicRsvpActionResult:
    token: str
    appointment_id: UUID
    appointment_status: str
    reminder_response_status: str
    offer_generation_triggered: bool = False


def schedule_reminders_for_appointment(
    db: Session,
    appointment: Appointment,
    now_utc: datetime | None = None,
) -> int:
    """Schedule reminders based on the MVP timing rules.

    Rule set:
    - appointment >72h away: reminders at -72h and -24h
    - appointment 24-72h away: reminder at -24h
    - appointment <24h away: one immediate reminder (scheduled_at=now)
    """
    now = now_utc or datetime.now(timezone.utc)
    if appointment.start_time <= now:
        return 0

    reminder_timing_json: dict | None = None
    reminder_channel = "email"
    if appointment.practice is not None and appointment.practice.settings is not None:
        reminder_channel = appointment.practice.settings.reminder_channel
        reminder_timing_json = appointment.practice.settings.reminder_timing_json
    scheduled_times = _calculate_schedule_times(appointment.start_time, now, reminder_timing_json=reminder_timing_json)
    created_count = 0
    for scheduled_at in scheduled_times:
        existing = db.scalar(
            select(Reminder).where(
                Reminder.appointment_id == appointment.id,
                Reminder.channel == reminder_channel,
                Reminder.scheduled_at == scheduled_at,
            )
        )
        if existing is not None:
            continue

        reminder = Reminder(
            appointment_id=appointment.id,
            channel=reminder_channel,
            scheduled_at=scheduled_at,
            token=secrets.token_urlsafe(32),
        )
        db.add(reminder)
        created_count += 1

    return created_count


def send_due_reminders(db: Session, now_utc: datetime | None = None, limit: int = 500) -> DueReminderRunResult:
    now = now_utc or datetime.now(timezone.utc)

    stmt = (
        select(Reminder)
        .options(
            joinedload(Reminder.appointment).joinedload(Appointment.patient),
            joinedload(Reminder.appointment).joinedload(Appointment.practice),
        )
        .where(
            Reminder.delivery_status == ReminderDeliveryStatus.pending,
            Reminder.response_status == ReminderResponseStatus.no_response,
            Reminder.scheduled_at <= now,
        )
        .order_by(Reminder.scheduled_at.asc())
        .limit(limit)
    )

    reminders = list(db.scalars(stmt).all())

    sent = 0
    failed = 0
    for reminder in reminders:
        appointment = reminder.appointment
        if appointment is None:
            reminder.delivery_status = ReminderDeliveryStatus.failed
            failed += 1
            continue

        result = send_reminder_email(reminder=reminder, appointment=appointment)
        if result.delivered:
            reminder.delivery_status = ReminderDeliveryStatus.sent
            reminder.sent_at = now
            if appointment.status == AppointmentStatus.scheduled:
                appointment.status = AppointmentStatus.reminder_sent
            sent += 1
        else:
            reminder.delivery_status = ReminderDeliveryStatus.failed
            failed += 1

    if reminders:
        db.commit()

    return DueReminderRunResult(processed=len(reminders), sent=sent, failed=failed)


def get_public_rsvp_by_token(db: Session, token: str) -> PublicRsvpView | None:
    reminder = _get_reminder_by_token(db=db, token=token)
    if reminder is None:
        return None

    appointment = reminder.appointment
    if appointment is None or appointment.practice is None:
        return None

    return PublicRsvpView(
        token=reminder.token,
        practice_name=appointment.practice.name,
        appointment_id=appointment.id,
        appointment_type=appointment.appointment_type,
        appointment_start=appointment.start_time,
        appointment_end=appointment.end_time,
        appointment_status=appointment.status.value,
        reminder_delivery_status=reminder.delivery_status.value,
        reminder_response_status=reminder.response_status.value,
    )


def confirm_by_token(db: Session, token: str) -> PublicRsvpActionResult | None:
    reminder = _get_reminder_by_token(db=db, token=token)
    if reminder is None or reminder.appointment is None:
        return None

    appointment = reminder.appointment

    reminder.response_status = ReminderResponseStatus.confirmed
    appointment.status = AppointmentStatus.confirmed

    write_audit_log(
        db,
        practice_id=appointment.practice_id,
        entity_type="appointment",
        entity_id=appointment.id,
        action="appointment_confirmed",
        metadata_json={"source": "public_rsvp", "token": token},
    )

    db.commit()
    db.refresh(reminder)
    db.refresh(appointment)

    return PublicRsvpActionResult(
        token=token,
        appointment_id=appointment.id,
        appointment_status=appointment.status.value,
        reminder_response_status=reminder.response_status.value,
        offer_generation_triggered=False,
    )


def cancel_by_token(db: Session, token: str, *, trigger_offers: bool = True) -> PublicRsvpActionResult | None:
    reminder = _get_reminder_by_token(db=db, token=token)
    if reminder is None or reminder.appointment is None:
        return None

    appointment = reminder.appointment

    reminder.response_status = ReminderResponseStatus.cancelled

    # Required behavior: cancelled -> open_slot and then trigger offer generation.
    appointment.status = AppointmentStatus.cancelled
    write_audit_log(
        db,
        practice_id=appointment.practice_id,
        entity_type="appointment",
        entity_id=appointment.id,
        action="appointment_cancelled",
        metadata_json={"source": "public_rsvp", "token": token},
    )

    appointment.status = AppointmentStatus.open_slot
    write_audit_log(
        db,
        practice_id=appointment.practice_id,
        entity_type="appointment",
        entity_id=appointment.id,
        action="open_slot_created",
        metadata_json={"source": "public_rsvp", "token": token},
    )

    db.commit()
    db.refresh(reminder)
    db.refresh(appointment)

    offer_generation_triggered = False
    if trigger_offers:
        offer_generation_triggered = _trigger_offer_generation(appointment.id)

    return PublicRsvpActionResult(
        token=token,
        appointment_id=appointment.id,
        appointment_status=appointment.status.value,
        reminder_response_status=reminder.response_status.value,
        offer_generation_triggered=offer_generation_triggered,
    )


def _trigger_offer_generation(appointment_id: UUID) -> bool:
    from app.tasks.dispatch import enqueue_offer_generation

    return enqueue_offer_generation(appointment_id)


def _get_reminder_by_token(db: Session, token: str) -> Reminder | None:
    stmt = (
        select(Reminder)
        .options(
            joinedload(Reminder.appointment).joinedload(Appointment.practice),
            joinedload(Reminder.appointment).joinedload(Appointment.patient),
        )
        .where(Reminder.token == token)
    )
    return db.scalar(stmt)


def _calculate_schedule_times(
    start_time: datetime,
    now_utc: datetime,
    reminder_timing_json: dict | None = None,
) -> list[datetime]:
    if reminder_timing_json and isinstance(reminder_timing_json, dict):
        offsets = reminder_timing_json.get("offset_hours")
        immediate_under_24h = bool(reminder_timing_json.get("immediate_under_24h", True))
        if isinstance(offsets, list):
            values = []
            for raw in offsets:
                try:
                    value = int(raw)
                except (TypeError, ValueError):
                    continue
                if value > 0:
                    values.append(value)
            values = sorted(set(values), reverse=True)
            scheduled = [start_time - timedelta(hours=value) for value in values if start_time - timedelta(hours=value) > now_utc]
            if scheduled:
                return scheduled
            if immediate_under_24h:
                return [now_utc]

    delta = start_time - now_utc

    if delta > timedelta(hours=72):
        return [start_time - timedelta(hours=72), start_time - timedelta(hours=24)]

    if delta > timedelta(hours=24):
        return [start_time - timedelta(hours=24)]

    return [now_utc]
