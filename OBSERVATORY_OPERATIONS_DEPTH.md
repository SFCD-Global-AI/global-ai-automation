# Observatory operations depth (plan/simulation)

Grand queue increment 377, v3.2066.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `observatory_operations_depth_work` and `observatory_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_observatory_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real observatory system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate telescope mounts for the public or collect visitor data.

CLI: `automation-toolkit observatory-operations-depth`. Example: `examples/observatory_operations_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (observatory_operations_depth_work)
- Memorial Wayfinding Labels (observatory_operations_depth_work)
- Memorial Queue Labels (observatory_operations_depth_work)
- Memorial Stock Labels (observatory_operations_depth_work)
- Memorial Accessibility Labels (observatory_operations_depth_work)
- Memorial Activity Labels (observatory_operations_depth_work)
- Memorial Maintenance Labels (observatory_operations_depth_admin)
- Memorial Lost Property Labels (observatory_operations_depth_admin)
- Memorial Incident Labels (observatory_operations_depth_admin)
- Memorial Event Labels (observatory_operations_depth_admin)
- Memorial Volunteer Labels (observatory_operations_depth_admin)
- Memorial Handover Labels (observatory_operations_depth_admin)
