from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.core.observability import merge_correlation_metadata


def write_audit_log(
    db: Session,
    *,
    practice_id: UUID,
    entity_type: str,
    entity_id: UUID,
    action: str,
    metadata_json: dict[str, Any] | list[Any] | None = None,
    user_id: UUID | None = None,
) -> AuditLog:
    metadata_with_context = merge_correlation_metadata(metadata_json)
    audit_log = AuditLog(
        practice_id=practice_id,
        user_id=user_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        metadata_json=metadata_with_context,
    )
    db.add(audit_log)
    return audit_log
