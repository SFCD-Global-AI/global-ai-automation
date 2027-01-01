# Coding clubs (plan/simulation)

Grand queue increment 150, v3.1839.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `club_activity` and `club_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: access_member_accounts, supervise_minors_alone, publish_member_work_without_consent, hold_member_passwords.

Never: access member accounts, supervise minors alone, publish member work without consent, hold member passwords, buy/sell/pay/send/delete.

CLI: `automation-toolkit coding-clubs`. Example: `examples/coding_clubs_demo.py`.

Scenarios:
- Project Labels (club_activity)
- Pair Work Labels (club_activity)
- Debugging Labels (club_activity)
- Presentation Labels (club_activity)
- Internet Safety Labels (club_activity)
- Accessibility Labels (club_activity)
- Membership Labels (club_admin)
- Guardian Consent Labels (club_admin)
- Room Labels (club_admin)
- Mentor Labels (club_admin)
- Equipment Labels (club_admin)
- Feedback Labels (club_admin)
