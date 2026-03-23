# Changelog

All notable changes to this project are documented in this file.

## [v1.0.0-rc1] - 2026-03-13

### Added
- Cookie-based auth hardening with refresh/logout endpoints and CSRF protection.
- Strict async offer generation path with queue health, retry/backoff, and DLQ support.
- Production email integration via Resend and structured delivery metadata.
- Queue observability endpoints and readiness checks with backlog thresholds.
- Frontend same-origin API proxy rewrite flow (`/api/v1/*` via `API_PROXY_TARGET`).
- Frontend Sentry instrumentation (client/server/global error capture).
- Playwright smoke coverage for login, import, waitlist, open-slot, public offer, settings persistence, and public RSVP.
- GDPR baseline operations for patient export/anonymization and retention cleanup.

### Changed
- CI now enforces backend/frontend/e2e gates and uploads test/runtime artifacts.
- CI includes tag-based deployment jobs for staging (`main`) and production (`v*` tags), with Railway hooks and Vercel CLI deploys.
- Deployment docs now define staging/prod env contracts and release run criteria.

### Fixed
- Frontend CSP adjusted to allow Next.js runtime hydration safely in app context.
- Cookie auth flow aligned with Vercel + Railway topology through same-origin requests.

## [Unreleased]

### Added
- Public marketing website pages: `/`, `/funktionen`, `/preise`, `/kontakt`, `/impressum`, `/datenschutz`.
- Shared marketing shell with public navigation, legal footer links, and "Demo anfragen" CTA.
- SEO baseline per public page (title/description/open graph/canonical metadata).
- New frontend env controls for website launch (`NEXT_PUBLIC_SITE_URL`, `NEXT_PUBLIC_DEMO_URL`, `NEXT_PUBLIC_CONTACT_EMAIL`).
- Playwright website smoke checks for public pages and CTA presence.
- Optional showcase-mode controls for public idea sharing (`NEXT_PUBLIC_SHOWCASE_MODE`, `NEXT_PUBLIC_GITHUB_REPO_URL`) with admin-route blocking.

### Changed
- Release/deployment documentation now includes public website release gates and proxy validation (`/api/v1/auth/me` must return 401 on frontend domain).
