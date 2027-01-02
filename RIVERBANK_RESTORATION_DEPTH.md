# Riverbank restoration depth (plan/simulation)

Grand queue increment 451, v3.2140.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `riverbank_restoration_depth_work` and `riverbank_restoration_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_riverbank_restoration_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real riverbank restoration system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter the river, cut bank vegetation or use chemicals.

CLI: `automation-toolkit riverbank-restoration-depth`. Example: `examples/riverbank_restoration_depth_demo.py`.

Scenarios:
- Riverbank restoration Intake Labels (riverbank_restoration_depth_work)
- Riverbank restoration Wayfinding Labels (riverbank_restoration_depth_work)
- Riverbank restoration Queue Labels (riverbank_restoration_depth_work)
- Riverbank restoration Stock Labels (riverbank_restoration_depth_work)
- Riverbank restoration Accessibility Labels (riverbank_restoration_depth_work)
- Riverbank restoration Activity Labels (riverbank_restoration_depth_work)
- Riverbank restoration Maintenance Labels (riverbank_restoration_depth_admin)
- Riverbank restoration Lost Property Labels (riverbank_restoration_depth_admin)
- Riverbank restoration Incident Labels (riverbank_restoration_depth_admin)
- Riverbank restoration Event Labels (riverbank_restoration_depth_admin)
- Riverbank restoration Volunteer Labels (riverbank_restoration_depth_admin)
- Riverbank restoration Handover Labels (riverbank_restoration_depth_admin)
