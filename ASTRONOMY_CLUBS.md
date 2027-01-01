# Astronomy clubs (plan/simulation)

Grand queue increment 152, v3.1841.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `club_activity` and `club_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: look_at_sun_through_telescope, supervise_minors_alone, certify_equipment_safety, hold_member_documents.

Never: look at sun through telescope, supervise minors alone, certify equipment safety, hold member documents, buy/sell/pay/send/delete.

CLI: `automation-toolkit astronomy-clubs`. Example: `examples/astronomy_clubs_demo.py`.

Scenarios:
- Sky Watch Labels (club_activity)
- Telescope Labels (club_activity)
- Dark Sky Labels (club_activity)
- Weather Labels (club_activity)
- Presentation Labels (club_activity)
- Accessibility Labels (club_activity)
- Membership Labels (club_admin)
- Guardian Consent Labels (club_admin)
- Room Labels (club_admin)
- Mentor Labels (club_admin)
- Equipment Labels (club_admin)
- Feedback Labels (club_admin)
