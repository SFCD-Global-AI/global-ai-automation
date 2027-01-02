# Poultry farm depth (plan/simulation)

Grand queue increment 362, v3.2051.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `poultry_farm_depth_work` and `poultry_farm_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_poultry_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real poultry system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never treat birds, decide food safety or cull animals.

CLI: `automation-toolkit poultry-farm-depth`. Example: `examples/poultry_farm_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (poultry_farm_depth_work)
- Memorial Wayfinding Labels (poultry_farm_depth_work)
- Memorial Queue Labels (poultry_farm_depth_work)
- Memorial Stock Labels (poultry_farm_depth_work)
- Memorial Accessibility Labels (poultry_farm_depth_work)
- Memorial Activity Labels (poultry_farm_depth_work)
- Memorial Maintenance Labels (poultry_farm_depth_admin)
- Memorial Lost Property Labels (poultry_farm_depth_admin)
- Memorial Incident Labels (poultry_farm_depth_admin)
- Memorial Event Labels (poultry_farm_depth_admin)
- Memorial Volunteer Labels (poultry_farm_depth_admin)
- Memorial Handover Labels (poultry_farm_depth_admin)
