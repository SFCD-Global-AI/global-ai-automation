# Theatre operations depth (plan/simulation)

Grand queue increment 330, v3.2019.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `theatre_operations_depth_work` and `theatre_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_theatre_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real theatre system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit theatre-operations-depth`. Example: `examples/theatre_operations_depth_demo.py`.

Scenarios:
- Theatre Intake Labels (theatre_operations_depth_work)
- Theatre Wayfinding Labels (theatre_operations_depth_work)
- Theatre Queue Labels (theatre_operations_depth_work)
- Theatre Stock Labels (theatre_operations_depth_work)
- Theatre Accessibility Labels (theatre_operations_depth_work)
- Theatre Activity Labels (theatre_operations_depth_work)
- Theatre Maintenance Labels (theatre_operations_depth_admin)
- Theatre Lost Property Labels (theatre_operations_depth_admin)
- Theatre Incident Labels (theatre_operations_depth_admin)
- Theatre Event Labels (theatre_operations_depth_admin)
- Theatre Volunteer Labels (theatre_operations_depth_admin)
- Theatre Handover Labels (theatre_operations_depth_admin)
