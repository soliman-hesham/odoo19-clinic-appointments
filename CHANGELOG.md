# Changelog

## 19.0.1.0.0 — 2026-12-15

First public release.

- Branches with working hours and slot length; services with duration and price; doctors with
  branches and services.
- Public booking page at `/clinic/book` (no login) and a confirmation page with the booking code.
- Appointment states: new, confirmed, attended, no-show, cancelled, with chatter tracking.
- Per-doctor overlap rule that refuses two appointments at the same datetime, on create and edit.
- Reception list and day calendar coloured per doctor.
- `available_slots()` helper and a `/clinic/slots` JSON route.
- Clinic Reception and Clinic Manager groups.
