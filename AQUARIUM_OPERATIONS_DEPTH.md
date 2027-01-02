# Aquarium operations depth (plan/simulation)

Grand queue increment 333, v3.2022.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `aquarium_operations_depth_work` and `aquarium_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_aquarium_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real aquarium system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit aquarium-operations-depth`. Example: `examples/aquarium_operations_depth_demo.py`.

Scenarios:
- Aquarium Intake Labels (aquarium_operations_depth_work)
- Aquarium Wayfinding Labels (aquarium_operations_depth_work)
- Aquarium Queue Labels (aquarium_operations_depth_work)
- Aquarium Stock Labels (aquarium_operations_depth_work)
- Aquarium Accessibility Labels (aquarium_operations_depth_work)
- Aquarium Activity Labels (aquarium_operations_depth_work)
- Aquarium Maintenance Labels (aquarium_operations_depth_admin)
- Aquarium Lost Property Labels (aquarium_operations_depth_admin)
- Aquarium Incident Labels (aquarium_operations_depth_admin)
- Aquarium Event Labels (aquarium_operations_depth_admin)
- Aquarium Volunteer Labels (aquarium_operations_depth_admin)
- Aquarium Handover Labels (aquarium_operations_depth_admin)
