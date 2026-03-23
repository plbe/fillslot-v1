from __future__ import annotations

from uuid import UUID

from sqlalchemy import ForeignKey, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class PracticeSetting(Base, TimestampMixin):
    __tablename__ = "practice_settings"

    practice_id: Mapped[UUID] = mapped_column(ForeignKey("practices.id", ondelete="CASCADE"), primary_key=True)
    reminder_timing_rule: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        default="if >72h: 72h+24h, if 24-72h: 24h, if <24h: immediate",
        server_default=text("'if >72h: 72h+24h, if 24-72h: 24h, if <24h: immediate'"),
    )
    reminder_channel: Mapped[str] = mapped_column(String(50), nullable=False, default="email", server_default=text("'email'"))
    reminder_subject: Mapped[str] = mapped_column(
        String(255), nullable=False, default="Erinnerung: Termin bei Ihrer Praxis", server_default=text("'Erinnerung: Termin bei Ihrer Praxis'")
    )
    offer_subject: Mapped[str] = mapped_column(
        String(255), nullable=False, default="Freier Termin bei Ihrer Praxis", server_default=text("'Freier Termin bei Ihrer Praxis'")
    )
    reminder_timing_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    practice = relationship("Practice", back_populates="settings")
