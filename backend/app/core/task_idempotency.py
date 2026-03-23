from __future__ import annotations

from redis import Redis

from app.core.config import settings


def acquire_idempotency_key(key: str, *, ttl_seconds: int = 120) -> bool:
    redis_client = Redis.from_url(settings.redis_url)
    try:
        return bool(redis_client.set(name=key, value="1", nx=True, ex=ttl_seconds))
    finally:
        redis_client.close()


def release_idempotency_key(key: str) -> None:
    redis_client = Redis.from_url(settings.redis_url)
    try:
        redis_client.delete(key)
    finally:
        redis_client.close()
