# Compost facility depth (plan/simulation)

Grand queue increment 411, v3.2100.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `compost_facility_depth_work` and `compost_facility_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_compost_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real compost facility system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate loaders, turn piles with machinery or handle contaminated waste.

CLI: `automation-toolkit compost-facility-depth`. Example: `examples/compost_facility_depth_demo.py`.

Scenarios:
- Compost facility Intake Labels (compost_facility_depth_work)
- Compost facility Wayfinding Labels (compost_facility_depth_work)
- Compost facility Queue Labels (compost_facility_depth_work)
- Compost facility Stock Labels (compost_facility_depth_work)
- Compost facility Accessibility Labels (compost_facility_depth_work)
- Compost facility Activity Labels (compost_facility_depth_work)
- Compost facility Maintenance Labels (compost_facility_depth_admin)
- Compost facility Lost Property Labels (compost_facility_depth_admin)
- Compost facility Incident Labels (compost_facility_depth_admin)
- Compost facility Event Labels (compost_facility_depth_admin)
- Compost facility Volunteer Labels (compost_facility_depth_admin)
- Compost facility Handover Labels (compost_facility_depth_admin)
