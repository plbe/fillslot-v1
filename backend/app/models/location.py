from __future__ import annotations

from uuid import UUID

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import UUIDTimestampBaseModel


class Location(UUIDTimestampBaseModel):
    __tablename__ = "locations"

    practice_id: Mapped[UUID] = mapped_column(ForeignKey("practices.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)

    practice = relationship("Practice", back_populates="locations")
    appointments = relationship("Appointment", back_populates="location")
    waitlist_entries = relationship("WaitlistEntry", back_populates="location")
