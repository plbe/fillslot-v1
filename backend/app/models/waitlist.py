from __future__ import annotations

from datetime import time
from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, Index, String, Time, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import UUIDTimestampBaseModel


class WaitlistEntry(UUIDTimestampBaseModel):
    __tablename__ = "waitlist_entries"
    __table_args__ = (
        Index("ix_waitlist_entries_practice_id", "practice_id"),
        Index("ix_waitlist_entries_active", "active"),
        Index("ix_waitlist_entries_practice_active_type", "practice_id", "active", "appointment_type"),
    )

    practice_id: Mapped[UUID] = mapped_column(ForeignKey("practices.id", ondelete="CASCADE"), nullable=False)
    patient_id: Mapped[UUID] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    appointment_type: Mapped[str] = mapped_column(String(255), nullable=False)
    preferred_weekdays: Mapped[list[str] | None] = mapped_column(JSONB, nullable=True)
    preferred_time_from: Mapped[time | None] = mapped_column(Time, nullable=True)
    preferred_time_to: Mapped[time | None] = mapped_column(Time, nullable=True)
    provider_id: Mapped[UUID | None] = mapped_column(ForeignKey("providers.id", ondelete="SET NULL"), nullable=True)
    location_id: Mapped[UUID | None] = mapped_column(ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=text("true"))

    practice = relationship("Practice", back_populates="waitlist_entries")
    patient = relationship("Patient", back_populates="waitlist_entries")
    provider = relationship("Provider", back_populates="waitlist_entries")
    location = relationship("Location", back_populates="waitlist_entries")
    slot_offers = relationship("SlotOffer", back_populates="waitlist_entry")
