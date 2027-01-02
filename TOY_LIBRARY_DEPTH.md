# Toy library depth (plan/simulation)

Grand queue increment 368, v3.2057.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `toy_library_depth_work` and `toy_library_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_toy_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real toy library system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never supervise children alone, certify toy safety or collect child data.

CLI: `automation-toolkit toy-library-depth`. Example: `examples/toy_library_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (toy_library_depth_work)
- Memorial Wayfinding Labels (toy_library_depth_work)
- Memorial Queue Labels (toy_library_depth_work)
- Memorial Stock Labels (toy_library_depth_work)
- Memorial Accessibility Labels (toy_library_depth_work)
- Memorial Activity Labels (toy_library_depth_work)
- Memorial Maintenance Labels (toy_library_depth_admin)
- Memorial Lost Property Labels (toy_library_depth_admin)
- Memorial Incident Labels (toy_library_depth_admin)
- Memorial Event Labels (toy_library_depth_admin)
- Memorial Volunteer Labels (toy_library_depth_admin)
- Memorial Handover Labels (toy_library_depth_admin)
