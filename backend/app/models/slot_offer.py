from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import UUID

from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import UUIDTimestampBaseModel


class SlotOfferStatus(str, Enum):
    sent = "sent"
    accepted = "accepted"
    expired = "expired"
    closed = "closed"


class SlotOffer(UUIDTimestampBaseModel):
    __tablename__ = "slot_offers"
    __table_args__ = (
        Index("ux_slot_offers_token", "token", unique=True),
        Index("ix_slot_offers_appointment_id", "appointment_id"),
        Index("ix_slot_offers_status", "status"),
        Index("ix_slot_offers_status_expires_at", "status", "expires_at"),
    )

    appointment_id: Mapped[UUID] = mapped_column(ForeignKey("appointments.id", ondelete="CASCADE"), nullable=False)
    waitlist_entry_id: Mapped[UUID] = mapped_column(ForeignKey("waitlist_entries.id", ondelete="CASCADE"), nullable=False)
    token: Mapped[str] = mapped_column(String(255), nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[SlotOfferStatus] = mapped_column(
        SQLEnum(SlotOfferStatus, name="slot_offer_status_enum"),
        nullable=False,
        default=SlotOfferStatus.sent,
        server_default=SlotOfferStatus.sent.value,
    )
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    appointment = relationship("Appointment", back_populates="slot_offers")
    waitlist_entry = relationship("WaitlistEntry", back_populates="slot_offers")
