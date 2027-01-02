# Butterfly house depth (plan/simulation)

Grand queue increment 432, v3.2121.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `butterfly_house_depth_work` and `butterfly_house_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_butterfly_house_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real butterfly house system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle insects, release species or spray chemicals.

CLI: `automation-toolkit butterfly-house-depth`. Example: `examples/butterfly_house_depth_demo.py`.

Scenarios:
- Butterfly house Intake Labels (butterfly_house_depth_work)
- Butterfly house Wayfinding Labels (butterfly_house_depth_work)
- Butterfly house Queue Labels (butterfly_house_depth_work)
- Butterfly house Stock Labels (butterfly_house_depth_work)
- Butterfly house Accessibility Labels (butterfly_house_depth_work)
- Butterfly house Activity Labels (butterfly_house_depth_work)
- Butterfly house Maintenance Labels (butterfly_house_depth_admin)
- Butterfly house Lost Property Labels (butterfly_house_depth_admin)
- Butterfly house Incident Labels (butterfly_house_depth_admin)
- Butterfly house Event Labels (butterfly_house_depth_admin)
- Butterfly house Volunteer Labels (butterfly_house_depth_admin)
- Butterfly house Handover Labels (butterfly_house_depth_admin)
