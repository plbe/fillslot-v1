# FillSlot Specification: Architecture and Project Structure

## High-level architecture
There are 4 components:

1. Admin web app
- login
- dashboard
- appointment list
- imports
- waitlist
- settings

2. Backend API
- authentication
- practice/user management
- CSV import
- appointment management
- reminders
- waitlist matching
- slot offers
- dashboard metrics

3. Background worker
- send due reminders
- generate offers for open slots
- expire outdated offers
- retry failed email jobs

4. Public patient pages
- confirm appointment
- cancel appointment
- accept an open slot offer

## Required folder structure
Use this exact structure:

```text
fillslot/
  frontend/
    app/
      login/
        page.tsx
      dashboard/
        page.tsx
      appointments/
        page.tsx
      imports/
        page.tsx
      waitlist/
        page.tsx
      settings/
        page.tsx
      public/
        rsvp/[token]/
          page.tsx
        offer/[token]/
          page.tsx
    components/
    lib/
    services/
    types/
    package.json

  backend/
    app/
      api/
        v1/
          auth.py
          practices.py
          appointments.py
          imports.py
          waitlist.py
          offers.py
          dashboard.py
          public.py
      core/
        config.py
        security.py
        database.py
      models/
        base.py
        practice.py
        user.py
        location.py
        provider.py
        patient.py
        appointment.py
        reminder.py
        waitlist.py
        slot_offer.py
        import_job.py
        audit_log.py
      schemas/
        auth.py
        practice.py
        appointment.py
        waitlist.py
        offer.py
        dashboard.py
        public.py
      services/
        auth_service.py
        csv_import_service.py
        reminder_service.py
        email_service.py
        matching_service.py
        offer_service.py
        dashboard_service.py
        audit_service.py
      tasks/
        celery_app.py
        reminder_tasks.py
        offer_tasks.py
        cleanup_tasks.py
      main.py
    alembic/
    tests/
    requirements.txt

  docker-compose.yml
  .env.example
  README.md
```

## Backend conventions
- Use FastAPI routers under `app/api/v1`
- Keep business logic in `app/services`
- Keep SQLAlchemy models separate per entity
- Use Alembic for migrations
- Use Pydantic response/request schemas
- Use dependency injection for DB session and auth user
- Every tenant-aware query must filter by `practice_id`

## Frontend conventions
- Use App Router in Next.js
- Use TypeScript everywhere
- Use server/client components pragmatically, keep it simple
- Use a small API client wrapper in `frontend/services`
- Do not overengineer state management; use local state and fetch patterns
- Build a clean admin UI, not a marketing site
