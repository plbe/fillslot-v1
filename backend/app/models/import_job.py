from __future__ import annotations

from uuid import UUID

from sqlalchemy import ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import UUIDTimestampBaseModel


class ImportJob(UUIDTimestampBaseModel):
    __tablename__ = "import_jobs"
    __table_args__ = (Index("ix_import_jobs_practice_created_at", "practice_id", "created_at"),)

    practice_id: Mapped[UUID] = mapped_column(ForeignKey("practices.id", ondelete="CASCADE"), nullable=False)
    filename: Mapped[str] = mapped_column(String(512), nullable=False)
    total_rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    successful_rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    failed_rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="processing", server_default="processing")
    error_report: Mapped[dict | list | None] = mapped_column(JSONB, nullable=True)

    practice = relationship("Practice", back_populates="import_jobs")
