from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import UUID

from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import UUIDTimestampBaseModel


class AppointmentStatus(str, Enum):
    scheduled = "scheduled"
    reminder_sent = "reminder_sent"
    confirmed = "confirmed"
    cancelled = "cancelled"
    open_slot = "open_slot"
    rebooked = "rebooked"
    no_show = "no_show"


class Appointment(UUIDTimestampBaseModel):
    __tablename__ = "appointments"
    __table_args__ = (
        Index("ix_appointments_practice_id", "practice_id"),
        Index("ix_appointments_start_time", "start_time"),
        Index("ix_appointments_status", "status"),
        Index("ix_appointments_practice_status_start_time", "practice_id", "status", "start_time"),
        Index("ix_appointments_practice_provider_start_time", "practice_id", "provider_id", "start_time"),
    )

    practice_id: Mapped[UUID] = mapped_column(ForeignKey("practices.id", ondelete="CASCADE"), nullable=False)
    patient_id: Mapped[UUID] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    provider_id: Mapped[UUID | None] = mapped_column(ForeignKey("providers.id", ondelete="SET NULL"), nullable=True)
    location_id: Mapped[UUID | None] = mapped_column(ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)
    external_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    appointment_type: Mapped[str] = mapped_column(String(255), nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[AppointmentStatus] = mapped_column(
        SQLEnum(AppointmentStatus, name="appointment_status_enum"),
        nullable=False,
        default=AppointmentStatus.scheduled,
        server_default=AppointmentStatus.scheduled.value,
    )
    source: Mapped[str] = mapped_column(String(50), nullable=False, default="csv_import", server_default="csv_import")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    practice = relationship("Practice", back_populates="appointments")
    patient = relationship("Patient", back_populates="appointments")
    provider = relationship("Provider", back_populates="appointments")
    location = relationship("Location", back_populates="appointments")
    reminders = relationship("Reminder", back_populates="appointment")
    slot_offers = relationship("SlotOffer", back_populates="appointment")
