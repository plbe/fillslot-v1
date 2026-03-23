from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from redis import Redis
from sentry_sdk import init as sentry_init
from sqlalchemy import text

from app.api.v1 import auth, appointments, dashboard, imports, offers, patients, practices, public, waitlist
from app.core.config import settings
from app.core.database import engine
from app.core.middleware import AccessLogMiddleware, CSRFMiddleware, RateLimitMiddleware, RequestIDMiddleware, SecurityHeadersMiddleware

logger = logging.getLogger("fillslot.health")

app = FastAPI(title="FillSlot API", version="0.1.0")

allowed_origins = [origin.strip() for origin in settings.allowed_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(AccessLogMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(CSRFMiddleware)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(practices.router, prefix="/api/v1/practices", tags=["practices"])
app.include_router(imports.router, prefix="/api/v1/imports", tags=["imports"])
app.include_router(appointments.router, prefix="/api/v1/appointments", tags=["appointments"])
app.include_router(waitlist.router, prefix="/api/v1/waitlist", tags=["waitlist"])
app.include_router(offers.router, prefix="/api/v1/offers", tags=["offers"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["dashboard"])
app.include_router(public.router, prefix="/api/v1/public", tags=["public"])
app.include_router(patients.router, prefix="/api/v1/patients", tags=["patients"])


@app.on_event("startup")
def on_startup() -> None:
    if settings.sentry_dsn:
        sentry_init(dsn=settings.sentry_dsn, traces_sample_rate=0.1, environment=settings.app_env)

    if settings.app_env == "production":
        if settings.secret_key == "change-me":
            raise RuntimeError("SECRET_KEY must be changed in production")
        if settings.email_provider == "resend" and not settings.resend_api_key:
            raise RuntimeError("RESEND_API_KEY is required when EMAIL_PROVIDER=resend in production")
        if not settings.auth_cookie_secure:
            raise RuntimeError("AUTH_COOKIE_SECURE must be true in production")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def ready() -> dict[str, str]:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))

    redis_client = Redis.from_url(settings.redis_url)
    try:
        redis_client.ping()
        queue_status_data = _collect_queue_status(redis_client)
    finally:
        redis_client.close()

    if queue_status_data["fail_state"]:
        raise HTTPException(status_code=503, detail=f"Queue backlog too high: {queue_status_data['max_queue_backlog']}")
    if queue_status_data["warn_state"]:
        logger.warning("Queue backlog warning: %s", queue_status_data["queues"])

    return {"status": "ready"}


@app.get("/ops/queues")
def queue_status() -> dict:
    redis_client = Redis.from_url(settings.redis_url)
    try:
        status_data = _collect_queue_status(redis_client)
    finally:
        redis_client.close()
    return status_data


def _queue_names() -> list[str]:
    return [name.strip() for name in settings.queue_names.split(",") if name.strip()]


def _collect_queue_status(redis_client: Redis) -> dict:
    queues: dict[str, int] = {}
    total_backlog = 0
    max_queue_backlog = 0
    oldest_age_sec: int | None = None

    for queue_name in _queue_names():
        length = int(redis_client.llen(queue_name))
        queues[queue_name] = length
        total_backlog += length
        max_queue_backlog = max(max_queue_backlog, length)
        if length > 0:
            item = redis_client.lindex(queue_name, -1)
            age_candidate = _extract_oldest_age_seconds(item)
            if age_candidate is not None:
                oldest_age_sec = age_candidate if oldest_age_sec is None else max(oldest_age_sec, age_candidate)

    dead_letter_size = int(redis_client.llen(settings.dlq_redis_key))
    warn_state = max_queue_backlog >= settings.queue_backlog_warn_threshold
    fail_state = max_queue_backlog >= settings.queue_backlog_fail_threshold

    return {
        "queues": queues,
        "backlog": total_backlog,
        "max_queue_backlog": max_queue_backlog,
        "dlq_key": settings.dlq_redis_key,
        "dlq_size": dead_letter_size,
        "oldest_job_age_sec": oldest_age_sec,
        "warn_threshold": settings.queue_backlog_warn_threshold,
        "fail_threshold": settings.queue_backlog_fail_threshold,
        "warn_state": warn_state,
        "fail_state": fail_state,
    }


def _extract_oldest_age_seconds(raw_item: bytes | str | None) -> int | None:
    if raw_item is None:
        return None
    try:
        payload = json.loads(raw_item.decode("utf-8") if isinstance(raw_item, bytes) else raw_item)
    except Exception:
        return None

    headers = payload.get("headers")
    if not isinstance(headers, dict):
        return None

    enqueued_at = headers.get("enqueued_at")
    if not isinstance(enqueued_at, str):
        return None

    try:
        queued_at = datetime.fromisoformat(enqueued_at.replace("Z", "+00:00"))
        if queued_at.tzinfo is None:
            queued_at = queued_at.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        age = int((now - queued_at).total_seconds())
        return max(age, 0)
    except Exception:
        return None
