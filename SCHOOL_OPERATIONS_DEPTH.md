# School operations depth (plan/simulation)

Grand queue increment 353, v3.2042.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `school_operations_depth_work` and `school_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_school_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real school system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never grade, discipline, supervise children alone or collect child data; qualified teacher responsible.

CLI: `automation-toolkit school-operations-depth`. Example: `examples/school_operations_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (school_operations_depth_work)
- Memorial Wayfinding Labels (school_operations_depth_work)
- Memorial Queue Labels (school_operations_depth_work)
- Memorial Stock Labels (school_operations_depth_work)
- Memorial Accessibility Labels (school_operations_depth_work)
- Memorial Activity Labels (school_operations_depth_work)
- Memorial Maintenance Labels (school_operations_depth_admin)
- Memorial Lost Property Labels (school_operations_depth_admin)
- Memorial Incident Labels (school_operations_depth_admin)
- Memorial Event Labels (school_operations_depth_admin)
- Memorial Volunteer Labels (school_operations_depth_admin)
- Memorial Handover Labels (school_operations_depth_admin)
