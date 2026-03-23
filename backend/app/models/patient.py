from __future__ import annotations

from uuid import UUID

from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import UUIDTimestampBaseModel


class Patient(UUIDTimestampBaseModel):
    __tablename__ = "patients"
    __table_args__ = (Index("ix_patients_practice_id", "practice_id"),)

    practice_id: Mapped[UUID] = mapped_column(ForeignKey("practices.id", ondelete="CASCADE"), nullable=False)
    first_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    preferred_contact_channel: Mapped[str] = mapped_column(
        String(50), nullable=False, default="email", server_default="email"
    )
    consent_status: Mapped[str] = mapped_column(String(50), nullable=False, default="unknown", server_default="unknown")

    practice = relationship("Practice", back_populates="patients")
    appointments = relationship("Appointment", back_populates="patient")
    waitlist_entries = relationship("WaitlistEntry", back_populates="patient")
