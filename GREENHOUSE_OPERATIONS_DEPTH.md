# Greenhouse operations depth (plan/simulation)

Grand queue increment 359, v3.2048.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `greenhouse_operations_depth_work` and `greenhouse_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_greenhouse_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real greenhouse system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never spray chemicals, dose fertilizer or diagnose plant disease.

CLI: `automation-toolkit greenhouse-operations-depth`. Example: `examples/greenhouse_operations_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (greenhouse_operations_depth_work)
- Memorial Wayfinding Labels (greenhouse_operations_depth_work)
- Memorial Queue Labels (greenhouse_operations_depth_work)
- Memorial Stock Labels (greenhouse_operations_depth_work)
- Memorial Accessibility Labels (greenhouse_operations_depth_work)
- Memorial Activity Labels (greenhouse_operations_depth_work)
- Memorial Maintenance Labels (greenhouse_operations_depth_admin)
- Memorial Lost Property Labels (greenhouse_operations_depth_admin)
- Memorial Incident Labels (greenhouse_operations_depth_admin)
- Memorial Event Labels (greenhouse_operations_depth_admin)
- Memorial Volunteer Labels (greenhouse_operations_depth_admin)
- Memorial Handover Labels (greenhouse_operations_depth_admin)
