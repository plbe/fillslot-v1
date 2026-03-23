from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from redis import Redis

from app.core.config import settings


def push_dead_letter(
    task_name: str,
    payload: dict[str, Any],
    error: str,
    *,
    request_id: str | None = None,
    task_id: str | None = None,
    attempt: int | None = None,
) -> None:
    message = {
        "task_name": task_name,
        "payload": payload,
        "error": error,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id,
        "task_id": task_id,
        "attempt": attempt,
    }
    redis_client = Redis.from_url(settings.redis_url)
    try:
        redis_client.lpush(settings.dlq_redis_key, json.dumps(message))
    finally:
        redis_client.close()
