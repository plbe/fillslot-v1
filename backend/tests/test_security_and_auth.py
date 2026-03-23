from __future__ import annotations

from app.core.config import settings


def test_login_sets_auth_and_csrf_cookies(client):
    register_res = client.post(
        "/api/v1/auth/register",
        json={"practice_name": "Cookie Practice", "email": "cookie@example.com", "password": "password123"},
    )
    assert register_res.status_code == 201

    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "cookie@example.com", "password": "password123"},
    )
    assert login_res.status_code == 200
    assert settings.auth_access_cookie_name in client.cookies
    assert settings.auth_refresh_cookie_name in client.cookies
    assert settings.csrf_cookie_name in client.cookies


def test_refresh_rotates_session_cookie(client):
    register_res = client.post(
        "/api/v1/auth/register",
        json={"practice_name": "Refresh Practice", "email": "refresh@example.com", "password": "password123"},
    )
    assert register_res.status_code == 201
    old_refresh = client.cookies.get(settings.auth_refresh_cookie_name)
    assert old_refresh

    refresh_res = client.post("/api/v1/auth/refresh")
    assert refresh_res.status_code == 200
    new_refresh = client.cookies.get(settings.auth_refresh_cookie_name)
    assert new_refresh
    assert new_refresh != old_refresh


def test_logout_revokes_cookie_session(client):
    register_res = client.post(
        "/api/v1/auth/register",
        json={"practice_name": "Logout Practice", "email": "logout@example.com", "password": "password123"},
    )
    assert register_res.status_code == 201
    csrf = client.cookies.get(settings.csrf_cookie_name)
    assert csrf

    logout_res = client.post("/api/v1/auth/logout", headers={settings.csrf_header_name: csrf})
    assert logout_res.status_code == 200
    assert client.cookies.get(settings.auth_access_cookie_name) is None
    assert client.cookies.get(settings.auth_refresh_cookie_name) is None


def test_csrf_blocks_mutating_cookie_auth_requests(client):
    register_res = client.post(
        "/api/v1/auth/register",
        json={"practice_name": "CSRF Practice", "email": "csrf@example.com", "password": "password123"},
    )
    assert register_res.status_code == 201

    # Cookie-authenticated mutating request without CSRF header must be blocked.
    blocked = client.post("/api/v1/practices/providers", json={"name": "Dr Blocked"})
    assert blocked.status_code == 403

    csrf = client.cookies.get(settings.csrf_cookie_name)
    assert csrf
    allowed = client.post(
        "/api/v1/practices/providers",
        json={"name": "Dr Allowed"},
        headers={settings.csrf_header_name: csrf},
    )
    assert allowed.status_code == 201


def test_auth_rate_limit(client, monkeypatch):
    monkeypatch.setattr(settings, "rate_limit_auth_per_minute", 4)
    client.post(
        "/api/v1/auth/register",
        json={"practice_name": "Rate Practice", "email": "rate@example.com", "password": "password123"},
    )

    for _ in range(3):
        res = client.post("/api/v1/auth/login", json={"email": "rate@example.com", "password": "password123"})
        assert res.status_code == 200

    limited = client.post("/api/v1/auth/login", json={"email": "rate@example.com", "password": "password123"})
    assert limited.status_code == 429


def test_practice_settings_are_persisted(client):
    register_res = client.post(
        "/api/v1/auth/register",
        json={"practice_name": "Settings Practice", "email": "settings@example.com", "password": "password123"},
    )
    assert register_res.status_code == 201
    csrf = client.cookies.get(settings.csrf_cookie_name)
    assert csrf

    patch_res = client.patch(
        "/api/v1/practices/me",
        json={
            "reminder_timing_rule": "custom rule",
            "reminder_channel": "email",
            "reminder_subject": "Custom Reminder Subject",
            "offer_subject": "Custom Offer Subject",
        },
        headers={settings.csrf_header_name: csrf},
    )
    assert patch_res.status_code == 200

    get_res = client.get("/api/v1/practices/me")
    assert get_res.status_code == 200
    body = get_res.json()
    assert body["reminder_timing_options"]["rule"] == "custom rule"
    assert body["email_template_preview"]["reminder_subject"] == "Custom Reminder Subject"
    assert body["email_template_preview"]["offer_subject"] == "Custom Offer Subject"


def test_queue_status_endpoint_shape(client):
    response = client.get("/ops/queues")
    assert response.status_code == 200
    body = response.json()
    assert "queues" in body
    assert "backlog" in body
    assert "max_queue_backlog" in body
    assert "dlq_key" in body
    assert "dlq_size" in body
    assert "oldest_job_age_sec" in body
    assert "warn_state" in body
    assert "fail_state" in body


def test_request_id_is_returned(client):
    response = client.get("/health", headers={"X-Request-ID": "test-request-id-123"})
    assert response.status_code == 200
    assert response.headers.get("X-Request-ID") == "test-request-id-123"


def test_ready_fails_when_queue_threshold_is_zero(client, monkeypatch):
    monkeypatch.setattr(settings, "queue_backlog_fail_threshold", 0)
    response = client.get("/ready")
    assert response.status_code == 503
