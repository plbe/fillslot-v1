# FillSlot Specification: Database Schema

Dieses Dokument beschreibt das geplante Datenmodell und die benoetigten Migrationen der MVP-Phase.

## practices
- id: UUID primary key
- name: string, required
- subscription_status: string, default `trial`
- created_at: datetime
- updated_at: datetime

## users
- id: UUID primary key
- practice_id: UUID FK practices.id, required
- email: string, unique, required
- password_hash: string, required
- role: string, required (`admin` or `staff`)
- is_active: boolean, default true
- created_at: datetime
- updated_at: datetime

## locations
- id: UUID primary key
- practice_id: UUID FK practices.id, required
- name: string, required
- address: text, nullable
- created_at: datetime
- updated_at: datetime

## providers
- id: UUID primary key
- practice_id: UUID FK practices.id, required
- name: string, required
- specialty: string, nullable
- created_at: datetime
- updated_at: datetime

## patients
- id: UUID primary key
- practice_id: UUID FK practices.id, required
- first_name: string, nullable
- last_name: string, nullable
- email: string, nullable
- phone: string, nullable
- preferred_contact_channel: string, default `email`
- consent_status: string, default `unknown`
- created_at: datetime
- updated_at: datetime

## appointments
- id: UUID primary key
- practice_id: UUID FK practices.id, required
- patient_id: UUID FK patients.id, required
- provider_id: UUID FK providers.id, nullable
- location_id: UUID FK locations.id, nullable
- external_id: string, nullable
- appointment_type: string, required
- start_time: datetime, required
- end_time: datetime, required
- status: string, default `scheduled`
- source: string, default `csv_import`
- notes: text, nullable
- created_at: datetime
- updated_at: datetime

Allowed appointment status values:
- scheduled
- reminder_sent
- confirmed
- cancelled
- open_slot
- rebooked
- no_show

## reminders
- id: UUID primary key
- appointment_id: UUID FK appointments.id, required
- channel: string, required
- scheduled_at: datetime, required
- sent_at: datetime, nullable
- delivery_status: string, default `pending`
- response_status: string, default `no_response`
- token: string, unique, required
- created_at: datetime
- updated_at: datetime

Allowed reminder delivery_status values:
- pending
- sent
- failed

Allowed reminder response_status values:
- no_response
- confirmed
- cancelled

## waitlist_entries
- id: UUID primary key
- practice_id: UUID FK practices.id, required
- patient_id: UUID FK patients.id, required
- appointment_type: string, required
- preferred_weekdays: string or JSON, nullable
- preferred_time_from: time, nullable
- preferred_time_to: time, nullable
- provider_id: UUID FK providers.id, nullable
- location_id: UUID FK locations.id, nullable
- active: boolean, default true
- created_at: datetime
- updated_at: datetime

## slot_offers
- id: UUID primary key
- appointment_id: UUID FK appointments.id, required
- waitlist_entry_id: UUID FK waitlist_entries.id, required
- token: string, unique, required
- sent_at: datetime, nullable
- expires_at: datetime, required
- status: string, default `sent`
- accepted_at: datetime, nullable
- created_at: datetime
- updated_at: datetime

Allowed slot offer status values:
- sent
- accepted
- expired
- closed

## import_jobs
- id: UUID primary key
- practice_id: UUID FK practices.id, required
- filename: string, required
- total_rows: integer, default 0
- successful_rows: integer, default 0
- failed_rows: integer, default 0
- status: string, default `processing`
- error_report: JSONB, nullable
- created_at: datetime
- updated_at: datetime

## audit_logs
- id: UUID primary key
- practice_id: UUID FK practices.id, required
- user_id: UUID FK users.id, nullable
- entity_type: string, required
- entity_id: UUID, required
- action: string, required
- metadata_json: JSONB, nullable
- created_at: datetime

## Required indexes and constraints
- unique index on users.email
- unique index on reminders.token
- unique index on slot_offers.token
- indexes on appointments.practice_id, appointments.start_time, appointments.status
- indexes on patients.practice_id
- indexes on waitlist_entries.practice_id, waitlist_entries.active
- indexes on slot_offers.appointment_id, slot_offers.status

## Base model requirement
Create a reusable SQLAlchemy base model with UUID primary keys and timestamp helpers where appropriate.
