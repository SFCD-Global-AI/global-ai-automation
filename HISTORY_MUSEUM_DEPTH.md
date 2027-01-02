# History museum depth (plan/simulation)

Grand queue increment 380, v3.2069.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `history_museum_depth_work` and `history_museum_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_history_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real history museum system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never restore, sell or excavate artifacts or collect visitor data.

CLI: `automation-toolkit history-museum-depth`. Example: `examples/history_museum_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (history_museum_depth_work)
- Memorial Wayfinding Labels (history_museum_depth_work)
- Memorial Queue Labels (history_museum_depth_work)
- Memorial Stock Labels (history_museum_depth_work)
- Memorial Accessibility Labels (history_museum_depth_work)
- Memorial Activity Labels (history_museum_depth_work)
- Memorial Maintenance Labels (history_museum_depth_admin)
- Memorial Lost Property Labels (history_museum_depth_admin)
- Memorial Incident Labels (history_museum_depth_admin)
- Memorial Event Labels (history_museum_depth_admin)
- Memorial Volunteer Labels (history_museum_depth_admin)
- Memorial Handover Labels (history_museum_depth_admin)
