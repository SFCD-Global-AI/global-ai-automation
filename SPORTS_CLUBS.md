# Sports clubs (plan/simulation)

Grand queue increment 154, v3.1843.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `club_activity` and `club_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: prescribe_training_or_treatment, supervise_minors_alone, decide_player_selection, ignore_injury_report.

Never: prescribe training or treatment, supervise minors alone, decide player selection, ignore injury report, buy/sell/pay/send/delete.

CLI: `automation-toolkit sports-clubs`. Example: `examples/sports_clubs_demo.py`.

Scenarios:
- Training Labels (club_activity)
- Warm Up Labels (club_activity)
- Hydration Labels (club_activity)
- Equipment Labels (club_activity)
- Match Day Labels (club_activity)
- Accessibility Labels (club_activity)
- Membership Labels (club_admin)
- Guardian Consent Labels (club_admin)
- Room Labels (club_admin)
- Coach Labels (club_admin)
- Budget Draft Labels (club_admin)
- Feedback Labels (club_admin)
