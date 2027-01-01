# Science clubs (plan/simulation)

Grand queue increment 149, v3.1838.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `club_activity` and `club_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: run_chemical_experiment_unsupervised, supervise_minors_alone, certify_experiment_safety, hold_member_documents.

Never: run chemical experiment unsupervised, supervise minors alone, certify experiment safety, hold member documents, buy/sell/pay/send/delete.

CLI: `automation-toolkit science-clubs`. Example: `examples/science_clubs_demo.py`.

Scenarios:
- Experiment Labels (club_activity)
- Safety Labels (club_activity)
- Materials Labels (club_activity)
- Observation Labels (club_activity)
- Presentation Labels (club_activity)
- Field Trip Labels (club_activity)
- Membership Labels (club_admin)
- Guardian Consent Labels (club_admin)
- Room Labels (club_admin)
- Mentor Labels (club_admin)
- Budget Draft Labels (club_admin)
- Feedback Labels (club_admin)
