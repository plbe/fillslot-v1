# FillSlot Specification: Services and Background Jobs

Dieses Dokument beschreibt die fachliche Aufteilung der Services und Hintergrundjobs in der MVP-Phase.

## auth_service.py
Responsibilities:
- register practice + admin user
- authenticate user
- issue JWT
- password hashing and verification

## csv_import_service.py
Responsibilities:
- load CSV file
- apply mapping
- validate rows
- create import summary
- upsert patients
- upsert appointments
- optionally resolve/create providers and locations
- trigger reminder scheduling for imported future appointments

CSV assumptions:
- UTF-8
- header row required
- prefer ISO datetime strings such as `2026-03-15 14:30:00`

## reminder_service.py
Responsibilities:
- create reminders for appointments
- define timing rules:
  - if appointment >72h away: schedule 72h and 24h reminders
  - if appointment between 24h and 72h away: schedule only 24h reminder
  - if appointment <24h away: optionally send immediate single reminder or skip, choose one simple rule and document it
- send due reminder emails
- maintain reminder and appointment state changes

## email_service.py
Responsibilities:
- send reminder email
- send slot offer email
- centralize template rendering
- surface delivery failures to caller

Use neutral messaging only. No diagnoses or medical details.

## matching_service.py
Responsibilities:
- find matching waitlist entries for an open slot
- apply these rules:
  - active=true
  - same appointment_type
  - preferred weekday matches if provided
  - appointment time within preferred range if provided
  - provider matches if waitlist entry specifies provider_id
  - location matches if waitlist entry specifies location_id
- sort results by:
  1. exact provider match
  2. exact location match
  3. oldest waitlist entry first
- return top candidates for offer generation

## offer_service.py
Responsibilities:
- create slot offers with expiry timestamps
- send top 3 offers
- accept offer atomically
- close or expire competing offers

Offer expiration rule:
- default 30 minutes after sending

## dashboard_service.py
Responsibilities:
- aggregate KPI metrics for current practice
- compute confirmation_rate and no_show_rate from appointment data
- provide today's list summary for dashboard

## audit_service.py
Responsibilities:
- write audit log entries with action and metadata_json

## Celery tasks
Create these tasks.

### reminder_tasks.py
- `send_due_reminders`
- runs periodically, e.g. every 5 minutes
- loads reminders where `scheduled_at <= now` and `delivery_status = pending`
- sends emails and updates status

### offer_tasks.py
- `generate_slot_offers_for_open_appointment(appointment_id)`
- finds matches
- creates up to 3 offers
- sends emails

### cleanup_tasks.py
- `expire_offers`
- runs periodically
- marks sent offers as expired if `expires_at < now`

## Idempotency requirements
Ensure these operations are safe against accidental duplicate execution:
- reminder sending
- open slot offer generation
- public offer acceptance
