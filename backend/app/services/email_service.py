from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import httpx

from app.core.config import settings
from app.models.appointment import Appointment
from app.models.reminder import Reminder


@dataclass
class EmailSendResult:
    provider: str
    recipient: str
    subject: str
    delivered: bool
    message_id: str | None = None
    error: str | None = None


def send_reminder_email(reminder: Reminder, appointment: Appointment) -> EmailSendResult:
    patient = appointment.patient
    practice = appointment.practice

    if patient is None:
        return EmailSendResult(
            provider=settings.email_provider,
            recipient="",
            subject="",
            delivered=False,
            error="appointment has no patient",
        )

    if not patient.email:
        return EmailSendResult(
            provider=settings.email_provider,
            recipient="",
            subject="",
            delivered=False,
            error="patient has no email",
        )

    practice_name = practice.name if practice is not None else "Ihre Praxis"
    if practice is not None and practice.settings is not None:
        subject = practice.settings.reminder_subject
    else:
        subject = f"Erinnerung: Termin bei {practice_name}"

    body = (
        f"Hallo,\n\n"
        f"dies ist eine Erinnerung fuer Ihren Termin am {appointment.start_time.isoformat()}.\n\n"
        f"Praxis: {practice_name}\n"
    )
    return _send_email(recipient=patient.email, subject=subject, body_text=body, message_reference=str(reminder.id))


def send_slot_offer_email(
    patient_email: str,
    practice_name: str,
    slot_start: datetime,
    offer_token: str,
    *,
    subject_override: str | None = None,
) -> EmailSendResult:
    if not patient_email:
        return EmailSendResult(
            provider=settings.email_provider,
            recipient="",
            subject="",
            delivered=False,
            error="patient email is missing",
        )

    subject = subject_override or f"Freier Termin bei {practice_name}"
    body = (
        f"Hallo,\n\n"
        f"es gibt einen freien Termin am {slot_start.isoformat()}.\n"
        f"Token: {offer_token}\n\n"
        f"Praxis: {practice_name}\n"
    )
    return _send_email(recipient=patient_email, subject=subject, body_text=body, message_reference=offer_token)


def _send_email(recipient: str, subject: str, body_text: str, message_reference: str) -> EmailSendResult:
    provider = settings.email_provider.strip().lower()
    if provider == "resend":
        if not settings.resend_api_key:
            return EmailSendResult(
                provider=provider,
                recipient=recipient,
                subject=subject,
                delivered=False,
                error="resend api key is missing",
            )

        try:
            payload: dict[str, object] = {
                "from": settings.email_from,
                "to": [recipient],
                "subject": subject,
                "text": body_text,
            }
            if settings.email_reply_to:
                payload["reply_to"] = settings.email_reply_to

            with httpx.Client(timeout=10.0) as client:
                response = client.post(
                    f"{settings.resend_base_url.rstrip('/')}/emails",
                    headers={"Authorization": f"Bearer {settings.resend_api_key}"},
                    json=payload,
                )
                response.raise_for_status()
                body = response.json()
                message_id = body.get("id")
                return EmailSendResult(
                    provider=provider,
                    recipient=recipient,
                    subject=subject,
                    delivered=True,
                    message_id=str(message_id) if message_id else None,
                )
        except Exception as exc:
            return EmailSendResult(
                provider=provider,
                recipient=recipient,
                subject=subject,
                delivered=False,
                error=str(exc),
            )

    pseudo_message_id = f"{provider}-{message_reference}"
    return EmailSendResult(
        provider=provider,
        recipient=recipient,
        subject=subject,
        delivered=True,
        message_id=pseudo_message_id,
    )
