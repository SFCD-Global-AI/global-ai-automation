# Robotics clubs (plan/simulation)

Grand queue increment 151, v3.1840.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `club_activity` and `club_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: operate_robot_near_people_unsupervised, repair_lithium_battery, supervise_minors_alone, certify_robot_safety.

Never: operate robot near people unsupervised, repair lithium battery, supervise minors alone, certify robot safety, buy/sell/pay/send/delete.

CLI: `automation-toolkit robotics-clubs`. Example: `examples/robotics_clubs_demo.py`.

Scenarios:
- Build Labels (club_activity)
- Safety Labels (club_activity)
- Coding Labels (club_activity)
- Test Arena Labels (club_activity)
- Presentation Labels (club_activity)
- Battery Labels (club_activity)
- Membership Labels (club_admin)
- Guardian Consent Labels (club_admin)
- Room Labels (club_admin)
- Mentor Labels (club_admin)
- Equipment Labels (club_admin)
- Feedback Labels (club_admin)
