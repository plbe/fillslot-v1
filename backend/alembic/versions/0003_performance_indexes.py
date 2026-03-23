"""Add performance-focused composite indexes

Revision ID: 0003_performance_indexes
Revises: 0002_auth_settings_and_retention
Create Date: 2026-03-22 16:20:00.000000
"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003_performance_indexes"
down_revision: Union[str, None] = "0002_auth_settings_and_retention"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "ix_appointments_practice_status_start_time",
        "appointments",
        ["practice_id", "status", "start_time"],
        unique=False,
    )
    op.create_index(
        "ix_appointments_practice_provider_start_time",
        "appointments",
        ["practice_id", "provider_id", "start_time"],
        unique=False,
    )
    op.create_index(
        "ix_waitlist_entries_practice_active_type",
        "waitlist_entries",
        ["practice_id", "active", "appointment_type"],
        unique=False,
    )
    op.create_index(
        "ix_slot_offers_status_expires_at",
        "slot_offers",
        ["status", "expires_at"],
        unique=False,
    )
    op.create_index(
        "ix_reminders_delivery_response_scheduled_at",
        "reminders",
        ["delivery_status", "response_status", "scheduled_at"],
        unique=False,
    )
    op.create_index(
        "ix_import_jobs_practice_created_at",
        "import_jobs",
        ["practice_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_audit_logs_practice_created_at",
        "audit_logs",
        ["practice_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_audit_logs_practice_created_at", table_name="audit_logs")
    op.drop_index("ix_import_jobs_practice_created_at", table_name="import_jobs")
    op.drop_index("ix_reminders_delivery_response_scheduled_at", table_name="reminders")
    op.drop_index("ix_slot_offers_status_expires_at", table_name="slot_offers")
    op.drop_index("ix_waitlist_entries_practice_active_type", table_name="waitlist_entries")
    op.drop_index("ix_appointments_practice_provider_start_time", table_name="appointments")
    op.drop_index("ix_appointments_practice_status_start_time", table_name="appointments")
