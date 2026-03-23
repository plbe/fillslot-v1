from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.audit_log import AuditLog
from app.models.refresh_token import RefreshToken
from app.models.reminder import Reminder
from app.models.slot_offer import SlotOffer


@dataclass
class RetentionCleanupResult:
    reminders_deleted: int
    offers_deleted: int
    audit_logs_deleted: int
    refresh_tokens_deleted: int


def cleanup_old_records(db: Session, now_utc: datetime | None = None) -> RetentionCleanupResult:
    now = now_utc or datetime.now(timezone.utc)
    reminder_cutoff = now - timedelta(days=settings.retention_days_reminders)
    offer_cutoff = now - timedelta(days=settings.retention_days_offers)
    audit_cutoff = now - timedelta(days=settings.retention_days_audit_logs)

    reminders_deleted = db.execute(delete(Reminder).where(Reminder.created_at < reminder_cutoff)).rowcount or 0
    offers_deleted = db.execute(delete(SlotOffer).where(SlotOffer.created_at < offer_cutoff)).rowcount or 0
    audit_logs_deleted = db.execute(delete(AuditLog).where(AuditLog.created_at < audit_cutoff)).rowcount or 0
    refresh_tokens_deleted = (
        db.execute(
            delete(RefreshToken).where(
                (RefreshToken.expires_at < now)
                | (RefreshToken.revoked_at.is_not(None) & (RefreshToken.updated_at < now - timedelta(days=7)))
            )
        ).rowcount
        or 0
    )
    db.commit()

    return RetentionCleanupResult(
        reminders_deleted=int(reminders_deleted),
        offers_deleted=int(offers_deleted),
        audit_logs_deleted=int(audit_logs_deleted),
        refresh_tokens_deleted=int(refresh_tokens_deleted),
    )
