# Environment Matrix

## 1) Topology
- Staging:
  - Railway: `api`, `worker`, `beat`, `postgres`, `redis`
  - Vercel: staging frontend project
- Production:
  - Railway: `api`, `worker`, `beat`, `postgres`, `redis`
  - Vercel: production frontend project

## 2) Required Variables by Environment

### 2.1 Shared
- `APP_ENV`
- `SECRET_KEY`
- `DATABASE_URL`
- `REDIS_URL`
- `ALLOWED_ORIGINS`
- `AUTH_COOKIE_SECURE`
- `AUTH_COOKIE_DOMAIN`
- `EMAIL_PROVIDER`
- `EMAIL_FROM`
- `EMAIL_REPLY_TO`
- `RESEND_API_KEY`
- `SENTRY_DSN`
- `NEXT_PUBLIC_SENTRY_DSN`
- `API_PROXY_TARGET`
- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_SITE_URL`
- `NEXT_PUBLIC_DEMO_URL`
- `NEXT_PUBLIC_CONTACT_EMAIL`
- `NEXT_PUBLIC_SHOWCASE_MODE`
- `NEXT_PUBLIC_GITHUB_REPO_URL`
- `QUEUE_NAMES`
- `QUEUE_BACKLOG_WARN_THRESHOLD`
- `QUEUE_BACKLOG_FAIL_THRESHOLD`
- `DLQ_REDIS_KEY`

### 2.2 Staging Defaults
- `APP_ENV=staging`
- `AUTH_COOKIE_SECURE=true`
- `NEXT_PUBLIC_API_BASE_URL=`
- `API_PROXY_TARGET=https://<public-railway-api-staging>.up.railway.app`
- `NEXT_PUBLIC_SITE_URL=https://<staging-frontend-domain>`
- `NEXT_PUBLIC_DEMO_URL=https://<external-demo-form-url>`
- `NEXT_PUBLIC_CONTACT_EMAIL=<contact@domain>`
- `NEXT_PUBLIC_SHOWCASE_MODE=false`
- `NEXT_PUBLIC_GITHUB_REPO_URL=https://github.com/<org>/<repo>`
- `QUEUE_BACKLOG_WARN_THRESHOLD=100`
- `QUEUE_BACKLOG_FAIL_THRESHOLD=1000`
- `DLQ_REDIS_KEY=fillslot:dlq`

### 2.3 Production Defaults
- `APP_ENV=production`
- `AUTH_COOKIE_SECURE=true`
- `NEXT_PUBLIC_API_BASE_URL=`
- `API_PROXY_TARGET=https://<public-railway-api-prod>.up.railway.app`
- `NEXT_PUBLIC_SITE_URL=https://fillslot.vercel.app`
- `NEXT_PUBLIC_DEMO_URL=https://<external-demo-form-url>`
- `NEXT_PUBLIC_CONTACT_EMAIL=<contact@domain>`
- `NEXT_PUBLIC_SHOWCASE_MODE=false`
- `NEXT_PUBLIC_GITHUB_REPO_URL=https://github.com/<org>/<repo>`
- `QUEUE_BACKLOG_WARN_THRESHOLD=100`
- `QUEUE_BACKLOG_FAIL_THRESHOLD=1000`
- `DLQ_REDIS_KEY=fillslot:dlq`

## 3) Deployment Secrets (GitHub Actions)
- Staging:
  - `RAILWAY_API_DEPLOY_HOOK_STAGING`
  - `RAILWAY_WORKER_DEPLOY_HOOK_STAGING`
  - `RAILWAY_BEAT_DEPLOY_HOOK_STAGING`
- Production:
  - `RAILWAY_API_DEPLOY_HOOK_PROD`
  - `RAILWAY_WORKER_DEPLOY_HOOK_PROD`
  - `RAILWAY_BEAT_DEPLOY_HOOK_PROD`
- Vercel CLI (shared/project-scoped):
  - `VERCEL_TOKEN`
  - `VERCEL_ORG_ID`
  - `VERCEL_PROJECT_ID_STAGING`
  - `VERCEL_PROJECT_ID_PROD`

## 4) Validation Checklist
- `/health` und `/ready` antworten mit 200.
- `/ops/queues` liefert Queue- und DLQ-Status.
- Frontend proxy check: `/api/v1/auth/me` liefert 401 (nicht `DNS_HOSTNAME_RESOLVED_PRIVATE`).
- Login + Dashboard + Public Token Flows funktionieren.
- Website check: `/`, `/funktionen`, `/preise`, `/kontakt`, `/impressum`, `/datenschutz` laden.
- Sentry Event aus Frontend und Backend sichtbar.
- Resend Testmail hat `message_id`.
