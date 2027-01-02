# Repair cafe depth (plan/simulation)

Grand queue increment 341, v3.2030.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `repair_cafe_depth_work` and `repair_cafe_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_repair_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real repair system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit repair-cafe-depth`. Example: `examples/repair_cafe_depth_demo.py`.

Scenarios:
- Repair Intake Labels (repair_cafe_depth_work)
- Repair Wayfinding Labels (repair_cafe_depth_work)
- Repair Queue Labels (repair_cafe_depth_work)
- Repair Stock Labels (repair_cafe_depth_work)
- Repair Accessibility Labels (repair_cafe_depth_work)
- Repair Activity Labels (repair_cafe_depth_work)
- Repair Maintenance Labels (repair_cafe_depth_admin)
- Repair Lost Property Labels (repair_cafe_depth_admin)
- Repair Incident Labels (repair_cafe_depth_admin)
- Repair Event Labels (repair_cafe_depth_admin)
- Repair Volunteer Labels (repair_cafe_depth_admin)
- Repair Handover Labels (repair_cafe_depth_admin)
