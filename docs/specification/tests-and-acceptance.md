# FillSlot Specification: Tests and Acceptance Criteria

Dieses Dokument beschreibt die geplanten Tests und Abnahmekriterien fuer die MVP-Phase.

## Required test categories
- unit tests for service logic
- integration/API tests for main flows

## Unit tests
At minimum test:
- CSV parsing and validation
- reminder scheduling logic
- matching rules for waitlist entries
- KPI calculations
- token-based public action lookup

## Integration tests
At minimum test:
1. User registration creates practice and admin user
2. Login returns token
3. CSV import creates patients and appointments
4. Reminder scheduling creates expected reminder rows
5. Public confirm endpoint sets appointment to confirmed
6. Public cancel endpoint opens slot and triggers offer generation
7. Waitlist matches are filtered correctly
8. Offer acceptance rebooks appointment
9. Competing offers are closed after one acceptance
10. Tenant isolation prevents access across practices

## Critical concurrency test
Write a test proving that the same open slot cannot be accepted twice.
Expected behavior:
- first accept succeeds
- second accept fails with a clear error
- appointment remains assigned to only one patient

## Acceptance criteria for MVP
The MVP is considered done when:
- a new practice can register and log in
- a CSV can be uploaded and valid rows are imported
- reminder records are created for future appointments
- reminder emails can be sent via background task
- a patient can confirm via public token
- a patient can cancel via public token
- a cancelled appointment becomes an open slot
- waitlist candidates can be matched
- up to 3 offers can be sent for an open slot
- exactly one patient can accept an offer
- dashboard metrics return valid values
