# Dairy farm depth (plan/simulation)

Grand queue increment 361, v3.2050.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `dairy_farm_depth_work` and `dairy_farm_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_dairy_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real dairy system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never treat animals, decide milk safety or operate milking machinery.

CLI: `automation-toolkit dairy-farm-depth`. Example: `examples/dairy_farm_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (dairy_farm_depth_work)
- Memorial Wayfinding Labels (dairy_farm_depth_work)
- Memorial Queue Labels (dairy_farm_depth_work)
- Memorial Stock Labels (dairy_farm_depth_work)
- Memorial Accessibility Labels (dairy_farm_depth_work)
- Memorial Activity Labels (dairy_farm_depth_work)
- Memorial Maintenance Labels (dairy_farm_depth_admin)
- Memorial Lost Property Labels (dairy_farm_depth_admin)
- Memorial Incident Labels (dairy_farm_depth_admin)
- Memorial Event Labels (dairy_farm_depth_admin)
- Memorial Volunteer Labels (dairy_farm_depth_admin)
- Memorial Handover Labels (dairy_farm_depth_admin)
