# Privacy and Operations Baseline (GDPR)

## Data Handling
- Tenant isolation is enforced via `practice_id`.
- Public actions are token-based and unauthenticated by design.
- Sensitive auth state uses HttpOnly cookies + CSRF header protection.

## Retention
- Scheduled cleanup task `cleanup.retention` removes old:
  - reminders (`RETENTION_DAYS_REMINDERS`)
  - slot offers (`RETENTION_DAYS_OFFERS`)
  - audit logs (`RETENTION_DAYS_AUDIT_LOGS`)
  - expired/revoked refresh tokens

## Queue Reliability
- Queue backlog is checked in `/ready` against thresholds (`QUEUE_BACKLOG_*`).
- Queue metrics are exposed via `/ops/queues` including `backlog`, `oldest_job_age_sec`, `warn_state`, `fail_state`.
- Task failures are retried with backoff and copied to dead-letter Redis list (`DLQ_REDIS_KEY`).

## Data Subject Operations
- Export patient data: `GET /api/v1/patients/{patient_id}/export`
- Anonymize patient data: `DELETE /api/v1/patients/{patient_id}`

## Security Controls
- Strict CORS allowlist via `ALLOWED_ORIGINS`.
- Security headers enabled (CSP, X-Frame-Options, HSTS in production, etc.).
- Rate limiting on auth and public token endpoints.
- Request IDs on all responses (`X-Request-ID`).

## Incident and Secrets
- Rotate `SECRET_KEY` and provider keys on incident.
- Revoke active sessions via refresh-token revocation path (`/auth/logout`).
- Track API and task failures via application logs and Sentry (if configured).
- DLQ entries include `request_id` and `task_id` for traceability.

## Operational SOPs
- Release Go/No-Go: `docs/RELEASE_CHECKLIST.md`
- Production incident/rollback/rotation procedures: `docs/RUNBOOK_PROD.md`
- Environment contract and deploy secrets: `docs/ENVIRONMENTS.md`
