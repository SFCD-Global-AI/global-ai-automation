# Stadium operations depth (plan/simulation)

Grand queue increment 329, v3.2018.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `stadium_operations_depth_work` and `stadium_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_stadium_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real stadium system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit stadium-operations-depth`. Example: `examples/stadium_operations_depth_demo.py`.

Scenarios:
- Stadium Intake Labels (stadium_operations_depth_work)
- Stadium Wayfinding Labels (stadium_operations_depth_work)
- Stadium Queue Labels (stadium_operations_depth_work)
- Stadium Stock Labels (stadium_operations_depth_work)
- Stadium Accessibility Labels (stadium_operations_depth_work)
- Stadium Activity Labels (stadium_operations_depth_work)
- Stadium Maintenance Labels (stadium_operations_depth_admin)
- Stadium Lost Property Labels (stadium_operations_depth_admin)
- Stadium Incident Labels (stadium_operations_depth_admin)
- Stadium Event Labels (stadium_operations_depth_admin)
- Stadium Volunteer Labels (stadium_operations_depth_admin)
- Stadium Handover Labels (stadium_operations_depth_admin)
