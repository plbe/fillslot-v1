from __future__ import annotations

from uuid import UUID

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import UUIDTimestampBaseModel


class Provider(UUIDTimestampBaseModel):
    __tablename__ = "providers"

    practice_id: Mapped[UUID] = mapped_column(ForeignKey("practices.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    specialty: Mapped[str | None] = mapped_column(String(255), nullable=True)

    practice = relationship("Practice", back_populates="providers")
    appointments = relationship("Appointment", back_populates="provider")
    waitlist_entries = relationship("WaitlistEntry", back_populates="provider")
