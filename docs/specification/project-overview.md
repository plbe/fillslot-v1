# FillSlot Specification: Project Overview

## Goal
MVP-Zielbild fuer ein B2B-SaaS fuer medizinische Praxen:
- imports appointments via CSV
- sends automatic email reminders
- lets patients confirm or cancel appointments via public links
- treats cancelled appointments as open slots
- offers those open slots to matching patients on a waitlist
- rebooks the slot on a first-come, first-served basis
- provides a simple dashboard with core KPIs

## Target users
- small to medium outpatient practices
- specialist practices with high-value appointments
- first pilot: dermatology, psychotherapy, physiotherapy, radiology, dental, private practice

## Explicit non-goals for MVP
- deep PVS/KIS integrations
- SMS/WhatsApp in v1
- billing
- online booking portal
- AI/ML no-show prediction
- mobile app
- enterprise role matrix

## Core flows
1. Practice user signs up and creates a practice
2. Practice uploads CSV with appointments
3. System imports patients and appointments
4. System schedules reminder emails
5. Patient clicks public link to confirm or cancel
6. Cancelled appointment becomes open slot
7. Matching engine finds suitable waitlist patients
8. Top matches receive slot offers
9. First patient to accept gets the slot
10. Dashboard shows confirmations, cancellations, open slots, rebookings

## Suggested stack
- Frontend: Next.js, TypeScript, Tailwind, shadcn/ui
- Backend: FastAPI, SQLAlchemy 2.x, Alembic, Pydantic
- Database: PostgreSQL
- Background jobs: Celery + Redis
- Email: Resend or Postmark
- Hosting: Vercel + Railway/Render/Hetzner

## Security and privacy requirements
- strict tenant isolation via practice_id
- HTTPS only
- password hashing
- public action tokens must be long and random
- neutral email content without diagnoses
- audit log for critical state changes
