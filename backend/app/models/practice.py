from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import UUIDTimestampBaseModel


class Practice(UUIDTimestampBaseModel):
    __tablename__ = "practices"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    subscription_status: Mapped[str] = mapped_column(String(50), nullable=False, default="trial", server_default="trial")

    users = relationship("User", back_populates="practice")
    locations = relationship("Location", back_populates="practice")
    providers = relationship("Provider", back_populates="practice")
    patients = relationship("Patient", back_populates="practice")
    appointments = relationship("Appointment", back_populates="practice")
    waitlist_entries = relationship("WaitlistEntry", back_populates="practice")
    import_jobs = relationship("ImportJob", back_populates="practice")
    audit_logs = relationship("AuditLog", back_populates="practice")
    settings = relationship("PracticeSetting", back_populates="practice", uselist=False, cascade="all, delete-orphan")
