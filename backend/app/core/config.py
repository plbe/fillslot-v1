from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FillSlot API"
    app_env: str = "development"
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 15
    refresh_token_expire_minutes: int = 60 * 24 * 7

    database_url: str = "postgresql+psycopg://fillslot:fillslot@localhost:5432/fillslot"
    redis_url: str = "redis://localhost:6379/0"

    allowed_origins: str = "http://localhost:3000"
    auth_cookie_secure: bool = False
    auth_cookie_domain: str | None = None
    auth_cookie_samesite: str = "lax"
    auth_access_cookie_name: str = "fillslot_access"
    auth_refresh_cookie_name: str = "fillslot_refresh"
    csrf_cookie_name: str = "fillslot_csrf"
    csrf_header_name: str = "X-CSRF-Token"

    celery_task_always_eager: bool = False
    queue_names: str = "celery"
    queue_backlog_warn_threshold: int = 100
    queue_backlog_fail_threshold: int = 1000
    dlq_redis_key: str = "fillslot:dlq"

    rate_limit_auth_per_minute: int = 30
    rate_limit_public_per_minute: int = 60

    retention_days_reminders: int = 180
    retention_days_offers: int = 180
    retention_days_audit_logs: int = 365

    email_provider: str = "resend"
    email_from: str = "noreply@example.com"
    email_reply_to: str | None = None
    resend_api_key: str | None = None
    resend_base_url: str = "https://api.resend.com"

    sentry_dsn: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
