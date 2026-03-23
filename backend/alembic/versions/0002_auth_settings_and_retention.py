"""Add auth/session and practice settings tables

Revision ID: 0002_auth_settings_and_retention
Revises: 0001_initial_schema
Create Date: 2026-03-13 10:20:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0002_auth_settings_and_retention"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "practice_settings",
        sa.Column("practice_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "reminder_timing_rule",
            sa.String(length=255),
            nullable=False,
            server_default=sa.text("'if >72h: 72h+24h, if 24-72h: 24h, if <24h: immediate'"),
        ),
        sa.Column("reminder_channel", sa.String(length=50), nullable=False, server_default=sa.text("'email'")),
        sa.Column(
            "reminder_subject",
            sa.String(length=255),
            nullable=False,
            server_default=sa.text("'Erinnerung: Termin bei Ihrer Praxis'"),
        ),
        sa.Column(
            "offer_subject",
            sa.String(length=255),
            nullable=False,
            server_default=sa.text("'Freier Termin bei Ihrer Praxis'"),
        ),
        sa.Column("reminder_timing_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["practice_id"], ["practices.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("practice_id"),
    )

    op.create_table(
        "refresh_tokens",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("token_hash", sa.String(length=255), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_refresh_tokens_user_id", "refresh_tokens", ["user_id"], unique=False)
    op.create_index("ix_refresh_tokens_token_hash", "refresh_tokens", ["token_hash"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_refresh_tokens_token_hash", table_name="refresh_tokens")
    op.drop_index("ix_refresh_tokens_user_id", table_name="refresh_tokens")
    op.drop_table("refresh_tokens")
    op.drop_table("practice_settings")
