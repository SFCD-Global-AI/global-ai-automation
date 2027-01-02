# Campsite operations depth (plan/simulation)

Grand queue increment 372, v3.2061.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `campsite_operations_depth_work` and `campsite_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_campsite_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real campsite system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never decide fire safety, cut trees or collect guest data.

CLI: `automation-toolkit campsite-operations-depth`. Example: `examples/campsite_operations_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (campsite_operations_depth_work)
- Memorial Wayfinding Labels (campsite_operations_depth_work)
- Memorial Queue Labels (campsite_operations_depth_work)
- Memorial Stock Labels (campsite_operations_depth_work)
- Memorial Accessibility Labels (campsite_operations_depth_work)
- Memorial Activity Labels (campsite_operations_depth_work)
- Memorial Maintenance Labels (campsite_operations_depth_admin)
- Memorial Lost Property Labels (campsite_operations_depth_admin)
- Memorial Incident Labels (campsite_operations_depth_admin)
- Memorial Event Labels (campsite_operations_depth_admin)
- Memorial Volunteer Labels (campsite_operations_depth_admin)
- Memorial Handover Labels (campsite_operations_depth_admin)
