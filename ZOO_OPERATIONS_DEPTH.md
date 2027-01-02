# Zoo operations depth (plan/simulation)

Grand queue increment 332, v3.2021.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `zoo_operations_depth_work` and `zoo_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_zoo_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real zoo system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit zoo-operations-depth`. Example: `examples/zoo_operations_depth_demo.py`.

Scenarios:
- Zoo Intake Labels (zoo_operations_depth_work)
- Zoo Wayfinding Labels (zoo_operations_depth_work)
- Zoo Queue Labels (zoo_operations_depth_work)
- Zoo Stock Labels (zoo_operations_depth_work)
- Zoo Accessibility Labels (zoo_operations_depth_work)
- Zoo Activity Labels (zoo_operations_depth_work)
- Zoo Maintenance Labels (zoo_operations_depth_admin)
- Zoo Lost Property Labels (zoo_operations_depth_admin)
- Zoo Incident Labels (zoo_operations_depth_admin)
- Zoo Event Labels (zoo_operations_depth_admin)
- Zoo Volunteer Labels (zoo_operations_depth_admin)
- Zoo Handover Labels (zoo_operations_depth_admin)
