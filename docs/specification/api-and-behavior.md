# FillSlot Specification: API and Behavior

Dieses Dokument beschreibt die geplanten API-Endpunkte und das erwartete Verhalten der MVP-Phase.

## Auth
- POST `/api/v1/auth/register`
- POST `/api/v1/auth/login`
- GET `/api/v1/auth/me`

### Auth behavior
- register creates a new practice and an admin user
- login returns JWT access token
- me returns current authenticated user and practice summary

## Practice routes
- GET `/api/v1/practices/me`
- PATCH `/api/v1/practices/me`
- POST `/api/v1/practices/locations`
- GET `/api/v1/practices/locations`
- POST `/api/v1/practices/providers`
- GET `/api/v1/practices/providers`

## Imports
- POST `/api/v1/imports/csv`
- GET `/api/v1/imports`
- GET `/api/v1/imports/{import_id}`

### CSV import behavior
- accept multipart upload
- parse header row
- support user-provided field mapping
- validate each row
- require: external_id, patient_first_name, appointment_type, start_time, end_time, and either email or phone
- create or update patient records
- create or update appointments by external_id + practice_id
- optionally create provider and location records if names are provided and not found
- create import_job record
- store row-level errors in error_report
- after import, schedule reminders for future appointments

## Appointments
- GET `/api/v1/appointments`
- GET `/api/v1/appointments/{appointment_id}`
- PATCH `/api/v1/appointments/{appointment_id}`
- POST `/api/v1/appointments/{appointment_id}/mark-no-show`
- POST `/api/v1/appointments/{appointment_id}/open-slot`

### Appointment behavior
- list supports filters: date_from, date_to, status, appointment_type, provider_id
- patch allows limited safe updates only
- mark-no-show sets status to `no_show`
- open-slot sets status to `open_slot` and triggers matching/offers generation

## Waitlist
- GET `/api/v1/waitlist`
- POST `/api/v1/waitlist`
- GET `/api/v1/waitlist/{waitlist_id}`
- PATCH `/api/v1/waitlist/{waitlist_id}`
- DELETE `/api/v1/waitlist/{waitlist_id}`

### Waitlist behavior
- create and update waitlist preferences
- delete should soft-disable by setting active=false unless hard delete is clearly simpler
- only records from the current practice are visible

## Offers
- POST `/api/v1/offers/generate/{appointment_id}`
- GET `/api/v1/offers`
- GET `/api/v1/offers/{offer_id}`

### Offer behavior
- generate uses matching service to create offers for up to 3 best candidates
- offer status must be updated when sent/accepted/expired/closed

## Dashboard
- GET `/api/v1/dashboard/metrics`
- GET `/api/v1/dashboard/today`

### Dashboard behavior
Return at least:
- appointments_today
- confirmed_today
- unconfirmed_upcoming
- cancelled_count
- open_slots_count
- rebooked_count
- no_show_rate
- confirmation_rate

## Public patient actions
- GET `/api/v1/public/rsvp/{token}`
- POST `/api/v1/public/rsvp/{token}/confirm`
- POST `/api/v1/public/rsvp/{token}/cancel`
- GET `/api/v1/public/offer/{token}`
- POST `/api/v1/public/offer/{token}/accept`

### Public RSVP behavior
- token identifies reminder
- confirm sets reminder.response_status=`confirmed` and appointment.status=`confirmed`
- cancel sets reminder.response_status=`cancelled`, appointment.status=`cancelled`, then appointment.status=`open_slot`, then triggers offer generation
- public pages require no login

### Public offer accept behavior
This must be atomic.
- find offer by token
- lock the appointment row (`SELECT ... FOR UPDATE` equivalent)
- verify appointment.status is still `open_slot`
- verify offer.status is still `sent`
- set current offer to `accepted`
- set accepted_at timestamp
- replace appointment.patient_id with patient from waitlist entry
- set appointment.status=`rebooked`
- close all competing sent offers for the same appointment
- commit transaction
- if already taken, return clear error response

## Audit logging
Write audit logs for:
- appointment confirmed
- appointment cancelled
- appointment marked no_show
- open slot created
- slot accepted
