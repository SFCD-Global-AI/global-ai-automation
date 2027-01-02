# University operations depth (plan/simulation)

Grand queue increment 354, v3.2043.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `university_operations_depth_work` and `university_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_university_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real university system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never grade, discipline, decide admissions or collect student data.

CLI: `automation-toolkit university-operations-depth`. Example: `examples/university_operations_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (university_operations_depth_work)
- Memorial Wayfinding Labels (university_operations_depth_work)
- Memorial Queue Labels (university_operations_depth_work)
- Memorial Stock Labels (university_operations_depth_work)
- Memorial Accessibility Labels (university_operations_depth_work)
- Memorial Activity Labels (university_operations_depth_work)
- Memorial Maintenance Labels (university_operations_depth_admin)
- Memorial Lost Property Labels (university_operations_depth_admin)
- Memorial Incident Labels (university_operations_depth_admin)
- Memorial Event Labels (university_operations_depth_admin)
- Memorial Volunteer Labels (university_operations_depth_admin)
- Memorial Handover Labels (university_operations_depth_admin)
