# Makerspace operations depth (plan/simulation)

Grand queue increment 375, v3.2064.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `makerspace_operations_depth_work` and `makerspace_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_makerspace_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real makerspace system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate dangerous tools, certify safety or supervise minors alone.

CLI: `automation-toolkit makerspace-operations-depth`. Example: `examples/makerspace_operations_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (makerspace_operations_depth_work)
- Memorial Wayfinding Labels (makerspace_operations_depth_work)
- Memorial Queue Labels (makerspace_operations_depth_work)
- Memorial Stock Labels (makerspace_operations_depth_work)
- Memorial Accessibility Labels (makerspace_operations_depth_work)
- Memorial Activity Labels (makerspace_operations_depth_work)
- Memorial Maintenance Labels (makerspace_operations_depth_admin)
- Memorial Lost Property Labels (makerspace_operations_depth_admin)
- Memorial Incident Labels (makerspace_operations_depth_admin)
- Memorial Event Labels (makerspace_operations_depth_admin)
- Memorial Volunteer Labels (makerspace_operations_depth_admin)
- Memorial Handover Labels (makerspace_operations_depth_admin)
