from __future__ import annotations

from datetime import datetime, timezone
import logging
import time
from uuid import uuid4

from fastapi import Request
from fastapi.responses import JSONResponse
from sentry_sdk import add_breadcrumb
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings
from app.core.observability import reset_request_id, set_request_id, set_sentry_correlation_tags
from app.core.rate_limit import rate_limiter

logger = logging.getLogger("fillslot.access")


MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
CSRF_EXEMPT_PATH_PREFIXES = (
    "/api/v1/auth/login",
    "/api/v1/auth/register",
    "/api/v1/auth/refresh",
    "/api/v1/public/",
    "/health",
    "/ready",
)


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid4())
        request.state.request_id = request_id
        token = set_request_id(request_id)
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            reset_request_id(token)


class AccessLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        started = time.perf_counter()
        response = await call_next(request)
        duration_ms = int((time.perf_counter() - started) * 1000)
        request_id = getattr(request.state, "request_id", "-")
        set_sentry_correlation_tags(endpoint=request.url.path)
        add_breadcrumb(
            category="http",
            message=f"{request.method} {request.url.path}",
            level="info",
            data={
                "request_id": request_id,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        logger.info(
            "request_id=%s method=%s path=%s status=%s duration_ms=%s client_ip=%s",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
            request.client.host if request.client else "-",
        )
        return response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'; form-action 'self'"
        )
        if settings.app_env == "production":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains; preload"
        return response


class CSRFMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method in MUTATING_METHODS and request.url.path.startswith("/api/"):
            if not request.url.path.startswith(CSRF_EXEMPT_PATH_PREFIXES):
                access_cookie = request.cookies.get(settings.auth_access_cookie_name)
                has_bearer_auth = request.headers.get("Authorization", "").lower().startswith("bearer ")
                if access_cookie and not has_bearer_auth:
                    csrf_cookie = request.cookies.get(settings.csrf_cookie_name)
                    csrf_header = request.headers.get(settings.csrf_header_name)
                    if not csrf_cookie or not csrf_header or csrf_cookie != csrf_header:
                        return JSONResponse(status_code=403, content={"detail": "CSRF validation failed"})

        return await call_next(request)


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        client_ip = request.client.host if request.client else "unknown"

        if path.startswith("/api/v1/auth/login") or path.startswith("/api/v1/auth/register") or path.startswith("/api/v1/auth/refresh"):
            decision = rate_limiter.check(
                key=f"auth:{client_ip}",
                limit=settings.rate_limit_auth_per_minute,
                window_seconds=60,
            )
            if not decision.allowed:
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Rate limit exceeded"},
                    headers={
                        "Retry-After": str(
                            max(int((decision.reset_at - datetime.now(timezone.utc)).total_seconds()), 1)
                        )
                    },
                )

        if path.startswith("/api/v1/public/"):
            decision = rate_limiter.check(
                key=f"public:{client_ip}",
                limit=settings.rate_limit_public_per_minute,
                window_seconds=60,
            )
            if not decision.allowed:
                return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})

        return await call_next(request)
