# Release Checklist (v1.0.0)

## 1) Candidate Freeze (`v1.0.0-rc1`)
- Scope freeze aktiv: nur Bugfixes, keine Feature-Erweiterungen.
- `CHANGELOG.md` aktualisiert.
- Alle offenen P1/P2 Tickets triagiert.
- CI-Gates sind gruen:
  - backend tests
  - frontend lint/build
  - security-audit
  - e2e smoke

## 2) Staging Go/No-Go
- Staging Deploy erfolgreich (API, Worker, Beat, Frontend).
- Website-Routen erfolgreich:
  - `/`
  - `/funktionen`
  - `/preise`
  - `/kontakt`
  - `/impressum`
  - `/datenschutz`
- Impressum/Datenschutz mit finalen Rechtstexten ersetzt (keine Platzhalter).
- CTA "Demo anfragen" verweist auf `NEXT_PUBLIC_DEMO_URL` (oder fallback `mailto:` wenn explizit gewuenscht).
- Auth flow getestet: Login, Refresh, Logout.
- Produktpfade getestet:
  - CSV import
  - waitlist create
  - open-slot -> offer generation
  - public offer accept
  - public RSVP confirm/cancel
  - settings save + reload persistence
- Runtime Checks:
  - `/health` -> 200
  - `/ready` -> 200
  - `/ops/queues` liefert Queue + DLQ Werte inkl. `backlog`, `oldest_job_age_sec`, `warn_state`, `fail_state`
  - `/api/v1/auth/me` auf Frontend-Domain liefert 401 (kein 404 / private hostname resolution)
- Observability:
  - Sentry event backend sichtbar
  - Sentry event frontend sichtbar
- Email:
  - Resend test mail hat gueltige `message_id`
- Datenschutz:
  - `GET /api/v1/patients/{id}/export` verifiziert
  - `DELETE /api/v1/patients/{id}` verifiziert
  - retention task einmal ausgefuehrt

## 3) Production Go/No-Go
- Alle CI-Jobs gruen auf dem Release Commit/Tag.
- Staging UAT schriftlich freigegeben.
- Vercel Deployment Protection fuer oeffentliche Website deaktiviert.
- DB Snapshot/Backup vor Deploy erstellt.
- Restore-Drill-Protokoll aktuell: `docs/BACKUP_RESTORE_DRILL.md`
- Rollback-Schritte getestet und dokumentiert.
- Hypercare-Owner fuer 72h benannt.

## 4) Release Tagging
- Tag fuer Staging Candidate: `v1.0.0-rc1`.
- Prod Tag nur nach Go/No-Go: `v1.0.0`.
- Prod-Deployment laeuft nur ueber `v*` Tag + GitHub Environment Approval.

## 5) Post-Release (72h Hypercare)
- 2x taeglich Monitoring-Review:
  - queue lag
  - DLQ size
  - auth/public endpoint error rate
  - resend failures
- Incident-Handling nach `docs/RUNBOOK_PROD.md`.
- Release-Status erst nach 72h ohne kritische Vorfaelle auf `stable`.
