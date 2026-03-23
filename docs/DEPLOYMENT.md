# Deployment (Vercel + Railway)

## Topology
- Frontend: Vercel (`frontend/`)
- Backend API: Railway service (`backend/`, `Procfile:web`)
- Worker: Railway service (`Procfile:worker`)
- Beat: Railway service (`Procfile:beat`)
- PostgreSQL: Railway managed Postgres
- Redis: Railway managed Redis

## Required Environment Variables
- `APP_ENV=production`
- `SECRET_KEY=<strong-random>`
- `DATABASE_URL=<postgresql+psycopg://...>`
- `REDIS_URL=<redis://...>`
- `ALLOWED_ORIGINS=https://<frontend-domain>`
- `AUTH_COOKIE_SECURE=true`
- `AUTH_COOKIE_DOMAIN=<frontend-domain>`
- `EMAIL_PROVIDER=resend`
- `EMAIL_FROM=<verified-sender@domain>`
- `EMAIL_REPLY_TO=<optional>`
- `RESEND_API_KEY=<key>`
- `SENTRY_DSN=<optional>`
- `NEXT_PUBLIC_SENTRY_DSN=<optional>`
- `API_PROXY_TARGET=https://<backend-domain>`
- `NEXT_PUBLIC_API_BASE_URL=` (leave empty to force same-origin `/api/v1` calls)
- `NEXT_PUBLIC_SITE_URL=https://fillslot.vercel.app`
- `NEXT_PUBLIC_DEMO_URL=https://<external-demo-form>`
- `NEXT_PUBLIC_CONTACT_EMAIL=<contact@domain>`
- `NEXT_PUBLIC_SHOWCASE_MODE=false` (set `true` for public idea-only launch without admin access)
- `NEXT_PUBLIC_GITHUB_REPO_URL=https://github.com/<org>/<repo>`
- `QUEUE_NAMES=celery`
- `QUEUE_BACKLOG_WARN_THRESHOLD=100`
- `QUEUE_BACKLOG_FAIL_THRESHOLD=1000`
- `DLQ_REDIS_KEY=fillslot:dlq`

## CI/CD Deploy Jobs
- `deploy-staging`: runs on push to `main` after `backend`, `frontend`, `e2e` jobs are green.
- `deploy-prod`: runs on tag `v*` after all gates are green and requires GitHub `production` environment approval.
- Deploy execution:
  - Railway via webhook secrets (`RAILWAY_*_DEPLOY_HOOK_STAGING`, `RAILWAY_*_DEPLOY_HOOK_PROD`)
  - Vercel via CLI (`npx vercel deploy`) using:
    - `VERCEL_TOKEN`
    - `VERCEL_ORG_ID`
    - `VERCEL_PROJECT_ID_STAGING`
    - `VERCEL_PROJECT_ID_PROD`

## Deploy Flow
1. Deploy backend service and run migrations: `alembic upgrade head`.
2. Deploy worker and beat services.
3. Deploy frontend with rewrite proxy enabled:
   - `API_PROXY_TARGET` points to a public Railway backend URL (`*.up.railway.app`), not private/internal hostnames.
   - keep `NEXT_PUBLIC_API_BASE_URL` empty so browser calls stay same-origin (`/api/v1/*`).
4. Ensure Vercel Deployment Protection is disabled for public production website access.
5. Verify `/health` and `/ready`.
6. Verify queue status and DLQ: `/ops/queues`.
7. Verify proxy correctness: `/api/v1/auth/me` returns 401 (not 404 private-host errors).
8. Run smoke checks (website pages, login, dashboard, import, public token flow).
9. Complete `docs/RELEASE_CHECKLIST.md` and archive the release decision.

## Rollback
- Re-deploy previous backend image.
- Re-run alembic downgrade only if migration rollback is explicitly required.
- Keep worker/beat versions aligned with web version.
