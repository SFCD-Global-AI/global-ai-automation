# Theatre groups (plan/simulation)

Grand queue increment 158, v3.1847.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `theatre_activity` and `theatre_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: operate_stage_rigging_unsupervised, supervise_minors_alone, repair_stage_electrics, publish_recording_without_consent.

Never: operate stage rigging unsupervised, supervise minors alone, repair stage electrics, publish recording without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit theatre-groups`. Example: `examples/theatre_groups_demo.py`.

Scenarios:
- Rehearsal Labels (theatre_activity)
- Script Labels (theatre_activity)
- Costume Labels (theatre_activity)
- Set Labels (theatre_activity)
- Lighting Labels (theatre_activity)
- Accessibility Labels (theatre_activity)
- Membership Labels (theatre_admin)
- Guardian Consent Labels (theatre_admin)
- Room Labels (theatre_admin)
- Director Labels (theatre_admin)
- Budget Draft Labels (theatre_admin)
- Feedback Labels (theatre_admin)
