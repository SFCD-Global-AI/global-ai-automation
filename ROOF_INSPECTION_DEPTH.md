# Roof inspection depth (plan/simulation)

Grand queue increment 346, v3.2035.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `roof_inspection_depth_work` and `roof_inspection_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_roof_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real roof system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit roof-inspection-depth`. Example: `examples/roof_inspection_depth_demo.py`.

Scenarios:
- Roof Intake Labels (roof_inspection_depth_work)
- Roof Wayfinding Labels (roof_inspection_depth_work)
- Roof Queue Labels (roof_inspection_depth_work)
- Roof Stock Labels (roof_inspection_depth_work)
- Roof Accessibility Labels (roof_inspection_depth_work)
- Roof Activity Labels (roof_inspection_depth_work)
- Roof Maintenance Labels (roof_inspection_depth_admin)
- Roof Lost Property Labels (roof_inspection_depth_admin)
- Roof Incident Labels (roof_inspection_depth_admin)
- Roof Event Labels (roof_inspection_depth_admin)
- Roof Volunteer Labels (roof_inspection_depth_admin)
- Roof Handover Labels (roof_inspection_depth_admin)
