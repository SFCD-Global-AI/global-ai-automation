# Skate park depth (plan/simulation)

Grand queue increment 423, v3.2112.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `skate_park_depth_work` and `skate_park_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_skate_park_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real skate park system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never treat injuries, certify ramps or supervise children alone.

CLI: `automation-toolkit skate-park-depth`. Example: `examples/skate_park_depth_demo.py`.

Scenarios:
- Skate park Intake Labels (skate_park_depth_work)
- Skate park Wayfinding Labels (skate_park_depth_work)
- Skate park Queue Labels (skate_park_depth_work)
- Skate park Stock Labels (skate_park_depth_work)
- Skate park Accessibility Labels (skate_park_depth_work)
- Skate park Activity Labels (skate_park_depth_work)
- Skate park Maintenance Labels (skate_park_depth_admin)
- Skate park Lost Property Labels (skate_park_depth_admin)
- Skate park Incident Labels (skate_park_depth_admin)
- Skate park Event Labels (skate_park_depth_admin)
- Skate park Volunteer Labels (skate_park_depth_admin)
- Skate park Handover Labels (skate_park_depth_admin)
