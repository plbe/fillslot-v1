from __future__ import annotations

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Literal
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session, joinedload

from app.models.appointment import Appointment, AppointmentStatus
from app.models.slot_offer import SlotOffer, SlotOfferStatus
from app.models.waitlist import WaitlistEntry
from app.services.audit_service import write_audit_log
from app.services.email_service import send_slot_offer_email
from app.services.matching_service import find_matching_waitlist_entries


class OfferValidationError(Exception):
    pass


@dataclass
class OfferGenerationResult:
    appointment_id: UUID
    offers_created: int
    reason: str | None = None


@dataclass
class PublicOfferView:
    token: str
    offer_id: UUID
    status: str
    practice_name: str
    appointment_id: UUID
    appointment_start: datetime
    appointment_end: datetime
    expires_at: datetime
    can_accept: bool
    message: str


@dataclass
class OfferAcceptResult:
    status: Literal["accepted", "not_found", "expired", "already_taken", "unavailable"]
    message: str
    offer_id: UUID | None = None
    appointment_id: UUID | None = None


def generate_slot_offers_for_open_appointment(
    db: Session,
    appointment_id: str,
    *,
    practice_id: UUID | None = None,
    max_candidates: int = 3,
) -> OfferGenerationResult:
    appointment_uuid = _parse_uuid(appointment_id)

    with db.begin():
        # Keep the lock query join-free: PostgreSQL rejects FOR UPDATE on nullable OUTER JOIN sides.
        stmt = select(Appointment).where(Appointment.id == appointment_uuid).with_for_update()
        appointment = db.scalar(stmt)
        if appointment is None:
            raise OfferValidationError("appointment_not_found")
        if practice_id is not None and appointment.practice_id != practice_id:
            raise OfferValidationError("appointment_not_found")

        if appointment.status != AppointmentStatus.open_slot:
            write_audit_log(
                db,
                practice_id=appointment.practice_id,
                entity_type="appointment",
                entity_id=appointment.id,
                action="offer_generation_skipped",
                metadata_json={"reason": "appointment_not_open_slot"},
            )
            return OfferGenerationResult(
                appointment_id=appointment.id,
                offers_created=0,
                reason="appointment_not_open_slot",
            )

        sent_count = db.scalar(
            select(func.count(SlotOffer.id)).where(
                SlotOffer.appointment_id == appointment.id,
                SlotOffer.status == SlotOfferStatus.sent,
            )
        )
        if sent_count and sent_count > 0:
            write_audit_log(
                db,
                practice_id=appointment.practice_id,
                entity_type="appointment",
                entity_id=appointment.id,
                action="offer_generation_skipped",
                metadata_json={"reason": "offers_already_sent"},
            )
            return OfferGenerationResult(
                appointment_id=appointment.id,
                offers_created=0,
                reason="offers_already_sent",
            )

        matches = find_matching_waitlist_entries(db=db, appointment=appointment, limit=max_candidates)
        if not matches:
            write_audit_log(
                db,
                practice_id=appointment.practice_id,
                entity_type="appointment",
                entity_id=appointment.id,
                action="offer_generation_skipped",
                metadata_json={"reason": "no_matches"},
            )
            return OfferGenerationResult(appointment_id=appointment.id, offers_created=0, reason="no_matches")

        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(minutes=30)
        created = 0

        practice_name = appointment.practice.name if appointment.practice is not None else "Ihre Praxis"
        offer_subject = (
            appointment.practice.settings.offer_subject
            if appointment.practice is not None and appointment.practice.settings is not None
            else f"Freier Termin bei {practice_name}"
        )

        for entry in matches[:max_candidates]:
            offer = SlotOffer(
                appointment_id=appointment.id,
                waitlist_entry_id=entry.id,
                token=secrets.token_urlsafe(32),
                sent_at=now,
                expires_at=expires_at,
                status=SlotOfferStatus.sent,
            )
            db.add(offer)
            db.flush()

            patient_email = entry.patient.email if entry.patient is not None else None
            if patient_email:
                send_slot_offer_email(
                    patient_email=patient_email,
                    practice_name=practice_name,
                    slot_start=appointment.start_time,
                    offer_token=offer.token,
                    subject_override=offer_subject,
                )

            created += 1

        write_audit_log(
            db,
            practice_id=appointment.practice_id,
            entity_type="appointment",
            entity_id=appointment.id,
            action="offers_generated",
            metadata_json={"offers_created": created},
        )
        return OfferGenerationResult(appointment_id=appointment.id, offers_created=created)


def list_offers_for_practice(db: Session, practice_id: UUID, *, limit: int = 100, offset: int = 0) -> list[SlotOffer]:
    stmt = (
        select(SlotOffer)
        .options(
            joinedload(SlotOffer.appointment).joinedload(Appointment.patient),
            joinedload(SlotOffer.waitlist_entry).joinedload(WaitlistEntry.patient),
        )
        .join(Appointment, SlotOffer.appointment_id == Appointment.id)
        .where(Appointment.practice_id == practice_id)
        .order_by(SlotOffer.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(stmt).all())


def get_offer_for_practice(db: Session, practice_id: UUID, offer_id: UUID) -> SlotOffer | None:
    stmt = (
        select(SlotOffer)
        .options(
            joinedload(SlotOffer.appointment).joinedload(Appointment.patient),
            joinedload(SlotOffer.waitlist_entry).joinedload(WaitlistEntry.patient),
        )
        .join(Appointment, SlotOffer.appointment_id == Appointment.id)
        .where(Appointment.practice_id == practice_id, SlotOffer.id == offer_id)
    )
    return db.scalar(stmt)


def get_public_offer_by_token(db: Session, token: str) -> PublicOfferView | None:
    stmt = (
        select(SlotOffer)
        .options(
            joinedload(SlotOffer.appointment).joinedload(Appointment.practice),
            joinedload(SlotOffer.waitlist_entry).joinedload(WaitlistEntry.patient),
        )
        .where(SlotOffer.token == token)
    )
    offer = db.scalar(stmt)
    if offer is None or offer.appointment is None:
        return None

    appointment = offer.appointment
    practice_name = appointment.practice.name if appointment.practice is not None else "Ihre Praxis"

    now = datetime.now(timezone.utc)
    effective_status = offer.status
    if offer.status == SlotOfferStatus.sent and offer.expires_at < now:
        effective_status = SlotOfferStatus.expired

    can_accept = False
    message = "Dieses Angebot ist derzeit nicht verfuegbar."

    if effective_status == SlotOfferStatus.sent and appointment.status == AppointmentStatus.open_slot:
        can_accept = True
        message = "Termin ist verfuegbar."
    elif effective_status == SlotOfferStatus.accepted:
        message = "Dieses Angebot wurde bereits angenommen."
    elif effective_status == SlotOfferStatus.expired:
        message = "Dieses Angebot ist abgelaufen."
    elif appointment.status != AppointmentStatus.open_slot:
        message = "Der Termin wurde bereits anderweitig vergeben."

    return PublicOfferView(
        token=offer.token,
        offer_id=offer.id,
        status=effective_status.value,
        practice_name=practice_name,
        appointment_id=appointment.id,
        appointment_start=appointment.start_time,
        appointment_end=appointment.end_time,
        expires_at=offer.expires_at,
        can_accept=can_accept,
        message=message,
    )


def accept_offer_by_token(db: Session, token: str) -> OfferAcceptResult:
    now = datetime.now(timezone.utc)

    with db.begin():
        offer = db.scalar(select(SlotOffer).where(SlotOffer.token == token))
        if offer is None:
            return OfferAcceptResult(status="not_found", message="Offer token not found")

        appointment = db.scalar(
            select(Appointment).where(Appointment.id == offer.appointment_id).with_for_update()
        )
        if appointment is None:
            return OfferAcceptResult(status="unavailable", message="Offer is no longer available", offer_id=offer.id)

        offer = db.scalar(select(SlotOffer).where(SlotOffer.id == offer.id).with_for_update())
        if offer is None:
            return OfferAcceptResult(status="not_found", message="Offer token not found")

        if offer.status == SlotOfferStatus.sent and offer.expires_at < now:
            offer.status = SlotOfferStatus.expired
            return OfferAcceptResult(
                status="expired",
                message="Offer has expired",
                offer_id=offer.id,
                appointment_id=appointment.id,
            )

        if appointment.status != AppointmentStatus.open_slot:
            if offer.status == SlotOfferStatus.sent:
                offer.status = SlotOfferStatus.closed
            return OfferAcceptResult(
                status="already_taken",
                message="Slot has already been taken",
                offer_id=offer.id,
                appointment_id=appointment.id,
            )

        if offer.status != SlotOfferStatus.sent:
            message = "Offer is no longer available"
            if offer.status == SlotOfferStatus.accepted:
                message = "Offer has already been accepted"
            elif offer.status == SlotOfferStatus.expired:
                message = "Offer has expired"
            return OfferAcceptResult(
                status="unavailable",
                message=message,
                offer_id=offer.id,
                appointment_id=appointment.id,
            )

        waitlist_entry = db.scalar(select(WaitlistEntry).where(WaitlistEntry.id == offer.waitlist_entry_id))
        if waitlist_entry is None:
            return OfferAcceptResult(
                status="unavailable",
                message="Offer has no waitlist entry",
                offer_id=offer.id,
                appointment_id=appointment.id,
            )

        offer.status = SlotOfferStatus.accepted
        offer.accepted_at = now

        appointment.patient_id = waitlist_entry.patient_id
        appointment.status = AppointmentStatus.rebooked

        db.execute(
            update(SlotOffer)
            .where(
                SlotOffer.appointment_id == appointment.id,
                SlotOffer.id != offer.id,
                SlotOffer.status == SlotOfferStatus.sent,
            )
            .values(status=SlotOfferStatus.closed)
        )

        write_audit_log(
            db,
            practice_id=appointment.practice_id,
            entity_type="appointment",
            entity_id=appointment.id,
            action="slot_accepted",
            metadata_json={
                "offer_id": str(offer.id),
                "waitlist_entry_id": str(waitlist_entry.id),
                "token": token,
            },
        )

        return OfferAcceptResult(
            status="accepted",
            message="Offer accepted",
            offer_id=offer.id,
            appointment_id=appointment.id,
        )


def expire_offers(db: Session, now_utc: datetime | None = None) -> int:
    now = now_utc or datetime.now(timezone.utc)
    updated = db.execute(
        update(SlotOffer)
        .where(SlotOffer.status == SlotOfferStatus.sent, SlotOffer.expires_at < now)
        .values(status=SlotOfferStatus.expired)
    )
    db.commit()
    return int(updated.rowcount or 0)


def _parse_uuid(value: str) -> UUID:
    try:
        return UUID(value)
    except ValueError as err:
        raise OfferValidationError("invalid_appointment_id") from err
