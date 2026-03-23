from __future__ import annotations

import json
import logging
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterator

from celery import Task

from app.core.observability import (
    get_request_id,
    get_task_id,
    reset_request_id,
    reset_task_id,
    set_request_id,
    set_sentry_correlation_tags,
    set_task_id,
)

logger = logging.getLogger("fillslot.worker")


def _extract_request_id(task: Task) -> str | None:
    headers = getattr(task.request, "headers", None)
    if isinstance(headers, dict):
        value = headers.get("x-request-id") or headers.get("X-Request-ID")
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


@contextmanager
def task_correlation_context(task: Task) -> Iterator[dict[str, str]]:
    request_id = _extract_request_id(task)
    task_id = str(getattr(task.request, "id", "") or "")
    request_token = set_request_id(request_id) if request_id else None
    task_token = set_task_id(task_id) if task_id else None
    try:
        set_sentry_correlation_tags(endpoint=task.name)
        payload: dict[str, str] = {}
        resolved_request_id = get_request_id()
        resolved_task_id = get_task_id()
        if resolved_request_id:
            payload["request_id"] = resolved_request_id
        if resolved_task_id:
            payload["task_id"] = resolved_task_id
        yield payload
    finally:
        if request_token is not None:
            reset_request_id(request_token)
        if task_token is not None:
            reset_task_id(task_token)


def log_task_event(*, task_name: str, event: str, extra_fields: dict[str, Any] | None = None) -> None:
    payload: dict[str, Any] = {
        "event": event,
        "task_name": task_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    request_id = get_request_id()
    task_id = get_task_id()
    if request_id:
        payload["request_id"] = request_id
    if task_id:
        payload["task_id"] = task_id
    if extra_fields:
        payload.update(extra_fields)
    logger.info(json.dumps(payload, ensure_ascii=False, default=str))
