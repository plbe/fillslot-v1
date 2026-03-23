# Performance Baseline

## Ziel
- Reproduzierbare Vorher/Nachher-Messung fuer Kernabfragen.
- Fokus auf p95-Latenz fuer produktkritische Pfade.

## Scope (v1)
- Dashboard-Metriken und Today-Listen
- Terminliste mit Filtern
- Wartelistenliste

## Messmethode
- Umgebung: Staging mit produktionsnahen Datenmengen.
- Pro Endpoint mindestens 200 Requests (warm cache) und 200 Requests (cold-ish).
- Metrik: p50/p95/p99, plus DB-Query-Dauer falls verfuegbar.

## Referenzabfragen
1. `GET /api/v1/dashboard/metrics`
2. `GET /api/v1/appointments?status=open_slot&limit=200`
3. `GET /api/v1/waitlist?limit=200`

## Ergebnisprotokoll
- Datum:
- Commit:
- Datensatzgroesse:
- p95 vor Index-/Query-Anpassung:
- p95 nach Index-/Query-Anpassung:
- Delta (%):

## Akzeptanz
- Fuer mindestens 2/3 Kernabfragen verbessert sich p95 messbar.
- Keine funktionalen Regressionen in Smoke-Tests.
