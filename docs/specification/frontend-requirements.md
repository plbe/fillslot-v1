# FillSlot Specification: Frontend Requirements

Dieses Dokument beschreibt den geplanten Frontend-Umfang fuer die MVP-Phase.

## General frontend rules
- Use Next.js App Router
- Use TypeScript
- Use Tailwind and shadcn/ui
- Keep UI clean and functional
- No marketing site needed
- No complex global state library unless truly necessary

## Pages to build

### `/login`
- email field
- password field
- submit button
- basic error handling

### `/dashboard`
Show:
- KPI cards:
  - appointments today
  - confirmed today
  - unconfirmed upcoming
  - cancelled count
  - open slots count
  - rebooked count
  - confirmation rate
  - no-show rate
- table/list of today’s appointments
- list of open slots
- list of unconfirmed upcoming appointments

### `/appointments`
- appointments table
- filters by date, status, appointment type, provider
- columns:
  - start time
  - patient
  - appointment type
  - provider
  - status
  - actions
- row click opens detail panel or detail page

### `/imports`
- CSV upload input
- mapping UI for CSV columns to required fields
- import button
- show import history and per-import summary

### `/waitlist`
- waitlist table
- create entry form
- edit entry form
- activate/deactivate entry
- columns:
  - patient
  - appointment type
  - preferred weekday/time
  - provider
  - location
  - active status

### `/settings`
- practice name
- reminder timing options
- email template preview or editable simple text fields

## Public pages

### `/public/rsvp/[token]`
Show:
- practice name
- appointment date and time
- button to confirm
- button to cancel
- clear success/error states

### `/public/offer/[token]`
Show:
- practice name
- offered slot date and time
- button to accept slot
- clear message if slot already taken or offer expired

## Frontend service layer
Create simple API wrappers for:
- auth
- dashboard
- appointments
- imports
- waitlist
- offers
- public actions

## Styling goal
Professional internal tool for a practice, not flashy startup UI.
