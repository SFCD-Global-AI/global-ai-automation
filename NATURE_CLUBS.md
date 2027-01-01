# Nature clubs (plan/simulation)

Grand queue increment 153, v3.1842.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `club_activity` and `club_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: handle_wildlife, supervise_minors_alone, enter_protected_area_without_permit, spray_pesticide.

Never: handle wildlife, supervise minors alone, enter protected area without permit, spray pesticide, buy/sell/pay/send/delete.

CLI: `automation-toolkit nature-clubs`. Example: `examples/nature_clubs_demo.py`.

Scenarios:
- Walk Labels (club_activity)
- Observation Labels (club_activity)
- Planting Labels (club_activity)
- Cleanup Labels (club_activity)
- Weather Labels (club_activity)
- Accessibility Labels (club_activity)
- Membership Labels (club_admin)
- Guardian Consent Labels (club_admin)
- Meeting Labels (club_admin)
- Mentor Labels (club_admin)
- Equipment Labels (club_admin)
- Feedback Labels (club_admin)
