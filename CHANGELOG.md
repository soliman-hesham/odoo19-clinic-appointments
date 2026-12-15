# Changelog

## 19.0.1.1.0 — 2026-12-15

- Fixed: the public booking page stored the time the patient typed as if it were UTC, so an 18:00
  booking showed as 20:00 on the reception calendar in Egypt. It is now read as the clinic's local
  time (company timezone) and converted to UTC, and the confirmation page shows the chosen time with
  its timezone.
- Fixed: `available_slots()` computed and returned slots in UTC instead of clinic time.
- Added: the booking page states which timezone the times are in.
- Added: three tests, including the 18:00-stays-18:00 regression test.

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
