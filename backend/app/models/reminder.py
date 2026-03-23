from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import UUID

from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import UUIDTimestampBaseModel


class ReminderDeliveryStatus(str, Enum):
    pending = "pending"
    sent = "sent"
    failed = "failed"


class ReminderResponseStatus(str, Enum):
    no_response = "no_response"
    confirmed = "confirmed"
    cancelled = "cancelled"


class Reminder(UUIDTimestampBaseModel):
    __tablename__ = "reminders"
    __table_args__ = (
        Index("ux_reminders_token", "token", unique=True),
        Index("ix_reminders_delivery_response_scheduled_at", "delivery_status", "response_status", "scheduled_at"),
    )

    appointment_id: Mapped[UUID] = mapped_column(ForeignKey("appointments.id", ondelete="CASCADE"), nullable=False)
    channel: Mapped[str] = mapped_column(String(50), nullable=False)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    delivery_status: Mapped[ReminderDeliveryStatus] = mapped_column(
        SQLEnum(ReminderDeliveryStatus, name="reminder_delivery_status_enum"),
        nullable=False,
        default=ReminderDeliveryStatus.pending,
        server_default=ReminderDeliveryStatus.pending.value,
    )
    response_status: Mapped[ReminderResponseStatus] = mapped_column(
        SQLEnum(ReminderResponseStatus, name="reminder_response_status_enum"),
        nullable=False,
        default=ReminderResponseStatus.no_response,
        server_default=ReminderResponseStatus.no_response.value,
    )
    token: Mapped[str] = mapped_column(String(255), nullable=False)

    appointment = relationship("Appointment", back_populates="reminders")
