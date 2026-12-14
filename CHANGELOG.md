# Changelog and deviations from the specification

## 0.3.0 — Working donation platform (owner's brief)

The owner asked for the product in the original brief rather than the spec's inquiry-only demo:
donation registration, expiry-date tracking, a nearby NGO directory, donation request management
and a medicine availability dashboard. This **deliberately goes beyond spec v2.0 section 4.1**,
where real medicine listing was out of scope.

Safeguards kept from the spec:
- Organizations are fictional samples, labelled "FICTIONAL SAMPLE — NOT VERIFIED".
- No personal data is collected (no names, phone numbers, addresses, prescriptions). Text that
  looks like an email or phone number is rejected.
- MediCycle never judges suitability. Donors make four declarations (sealed, no refrigeration,
  not controlled, not recalled). Expired items are rejected and active items auto-expire.
- Only the organization accepts or declines, and any handover happens outside MediCycle.
- The organization workspace is a demo with no real sign-in (decision D-04 is still open).
- Donors have no accounts. A private manage code (stored as a SHA-256 hash) proves ownership.

Still blocking any real launch: decisions D-01 to D-08 (legal, partners, authentication, hosting,
retention, verification, support).

## 0.2.0 — Spec milestones M3–M5
Demo inquiry, review queue, dashboard and status history (replaced in 0.3.0).

## 0.1.0 — Spec milestones M1–M2
Scaffold and public information pages.
