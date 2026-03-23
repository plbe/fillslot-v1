# Backup / Restore Drill (Staging)

## Ziel
- Nachweisen, dass Restore im Incidentfall innerhalb akzeptabler Zeit funktioniert.

## Voraussetzungen
- Aktueller DB-Snapshot aus Produktion oder staging-nahe Daten.
- Zugriff auf Railway Postgres (Staging).
- Wartungsfenster fuer den Drill.

## Ablauf
1. Snapshot-ID dokumentieren.
2. Aktuelle Staging-DB-Verbindung sichern (`DATABASE_URL` vor Restore notieren).
3. Restore auf Staging-DB einspielen.
4. API/Worker/Beat neu starten.
5. Post-Restore Checks:
   - `GET /health` -> 200
   - `GET /ready` -> 200
   - `GET /ops/queues` liefert Werte
   - Login, Dashboard, Open-Slot-Smoke
6. Ergebnis dokumentieren:
   - Startzeit / Endzeit
   - Dauer
   - Probleme/Abweichungen
   - Korrekturmassnahmen

## Erfolgskriterien
- Wiederherstellung ohne Datenfehler in den Kernpfaden.
- Recovery-Zeit innerhalb des internen Ziels.
- Runbook bei Abweichungen aktualisiert.

## Protokoll
- Datum:
- Ausfuehrende Person:
- Snapshot-Quelle:
- Dauer:
- Ergebnis:
- Follow-ups:
