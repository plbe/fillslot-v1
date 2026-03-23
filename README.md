# FillSlot

FillSlot ist eine Open-Source-Webanwendung fuer Praxen, um ausgefallene Termine strukturiert nachzubesetzen.
Der Fokus liegt auf stabilen Kernablaeufen statt Feature-Breite.

## Kernfunktionen
- CSV-Import von Terminen
- Oeffentliche RSVP-Links (Bestaetigen / Absagen)
- Automatische Nachbesetzung freier Slots ueber Warteliste
- Dashboard fuer Auslastung und Prozessstatus
- Hintergrundjobs fuer Offer- und Reminder-Prozesse

## Tech Stack
- Frontend: Next.js (TypeScript, Tailwind)
- Backend: FastAPI + SQLAlchemy + Alembic
- Queue: Celery + Redis
- Datenbank: PostgreSQL

## Schnellstart lokal

### Voraussetzungen
- Docker
- Python 3.11+
- Node.js 20+

### 1) Infrastruktur starten
```bash
docker compose up -d postgres redis
```

### 2) Backend starten
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3) Frontend starten
```bash
cd frontend
npm install
npm run dev
```

### Lokale URLs
- Frontend: `http://localhost:3000`
- OpenAPI: `http://localhost:8000/docs`

### Seed-Login
- E-Mail: `admin@fillslot.local`
- Passwort: `password123`

## Hintergrundjobs lokal (optional)
```bash
cd backend
source .venv/bin/activate
celery -A app.tasks.celery_app.celery_app worker --loglevel=info
celery -A app.tasks.celery_app.celery_app beat --loglevel=info
```

## Tests
```bash
# Backend
cd backend && source .venv/bin/activate && pytest -q

# Frontend
cd frontend && npm run lint && npm run build

# E2E
cd frontend && npm run test:e2e
```

## Deployment
- Frontend auf Vercel
- Backend, Worker, Beat, Postgres und Redis auf Railway

Wichtige Frontend-ENV fuer Vercel:
- `API_PROXY_TARGET` auf die oeffentliche Railway-API-URL setzen
- `NEXT_PUBLIC_API_BASE_URL` leer lassen

## Dokumentation
Eine komplette Uebersicht findest du in [docs/README.md](docs/README.md).

## Lizenz
MIT, siehe [LICENSE](LICENSE).
