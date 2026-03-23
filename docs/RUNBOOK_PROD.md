# Production Runbook (v1.0.0)

## 1) Incident Classification
- `P1`:
  - API nicht erreichbar
  - Auth/Login komplett ausgefallen
  - Public offer/RSVP Kernfunktion komplett ausgefallen
  - Datenintegritaetsfehler mit Patienten-/Terminbezug
- `P2`:
  - Teilfunktion ausgefallen, Workaround vorhanden
  - Queue-Lag dauerhaft ueber Warnschwelle
  - Erhoehte, aber nicht kritische Error Rate
- Time-to-Mitigation Ziele:
  - `P1`: <= 30 Minuten
  - `P2`: <= 4 Stunden

## 2) Standard Health Checks
- API:
  - `GET /health` (Liveness)
  - `GET /ready` (DB/Redis/Queue Readiness)
  - `GET /ops/queues` (queue + DLQ Zustand inkl. backlog, oldest age, warn/fail state)
- Frontend:
  - Login-Seite erreichbar
  - Dashboard fuer Admin ladbar
- Worker/Beat:
  - Railway Service Status `healthy`
  - offer/reminder tasks werden abgearbeitet

## 3) Rollback Procedure
- Trigger:
  - P1 Incident nach Release
  - Daten-/Auth-Regression ohne schnellen Hotfix
- Schritte:
  - Vorherigen stabilen Release Tag identifizieren.
  - Railway API auf vorherigen Build/Deploy zuruecksetzen.
  - Railway Worker + Beat auf denselben Stand zuruecksetzen.
  - Vercel Frontend auf vorherigen Deploy Promotion-Stand zuruecksetzen.
  - Health Checks erneut pruefen (`/health`, `/ready`, `/ops/queues`).
  - Go/No-Go kommunizieren und Incident protokollieren.
- Migrations:
  - Alembic downgrade nur nach expliziter DB-Freigabe.
  - Bevorzugt vorwaertsgerichteter Hotfix statt Schema-Rollback.

## 4) Secret Rotation

### 4.1 `SECRET_KEY`
- Rotation Trigger:
  - Security Incident
  - geplanter Quartalswechsel
- Schritte:
  - Neuen starken Key erzeugen.
  - Staging testen.
  - In Prod setzen und API neu deployen.
  - Hinweis: bestehende Sessions werden invalidiert.

### 4.2 `RESEND_API_KEY`
- Rotation Trigger:
  - Key Leak Verdacht
  - geplanter Turnus
- Schritte:
  - Neuen Key in Resend erstellen.
  - In Staging setzen und Testmail senden.
  - In Prod setzen, Worker/API neu deployen.
  - Alte Keys danach deaktivieren.

### 4.3 `SENTRY_DSN` / `NEXT_PUBLIC_SENTRY_DSN`
- Rotation Trigger:
  - Credential Leak
  - Projekt-Umzug
- Schritte:
  - Neue DSNs in Sentry erzeugen.
  - Staging/Prod env aktualisieren.
  - Test Events in Frontend und Backend senden.

## 5) GDPR Operations SOP

### 5.1 Datenexport
- Endpoint: `GET /api/v1/patients/{patient_id}/export`
- Ablauf:
  - Anfrage erfassen (Ticket-ID).
  - Patient und Praxiskontext validieren.
  - Export durchfuehren und sicher uebergeben.
  - Ticket mit Zeitstempel + Verantwortlichem schliessen.

### 5.2 Anonymisierung
- Endpoint: `DELETE /api/v1/patients/{patient_id}`
- Ablauf:
  - Auftrag/Freigabe dokumentieren.
  - Anonymisierung ausfuehren.
  - Audit-Eintrag und Ergebnis pruefen.
  - Ticket abschliessen.

## 6) Queue / DLQ Handling
- Warnung:
  - Queue >= `QUEUE_BACKLOG_WARN_THRESHOLD`
- Kritisch:
  - Queue >= `QUEUE_BACKLOG_FAIL_THRESHOLD`
  - `/ops/queues.fail_state = true`
  - oder DLQ waechst kontinuierlich
- Massnahmen:
  - Worker Health pruefen.
  - Redis Erreichbarkeit pruefen.
  - Fehler im DLQ analysieren (inkl. `request_id`/`task_id` Korrelation).
  - Gezielten Redeploy von Worker/Beat durchfuehren.

## 8) Rate-Limit-Policy
- Auth-Endpunkte (`/api/v1/auth/*`):
  - Richtwert: `RATE_LIMIT_AUTH_PER_MINUTE`
- Public-Token-Endpunkte (`/api/v1/public/*`):
  - Richtwert: `RATE_LIMIT_PUBLIC_PER_MINUTE`
- Bei auffaelligen 429-Spitzen:
  - Client-IP Muster pruefen
  - Missbrauch/WAF pruefen
  - Schwellen nur mit Change-Log und Incidentbezug anpassen

## 7) Kommunikationskette
- P1:
  - On-call Engineer sofort
  - Product Owner informieren
  - Stakeholder Update alle 30 Minuten
- P2:
  - On-call Engineer
  - Product Owner innerhalb 1 Stunde
  - Stakeholder Update stundenweise
