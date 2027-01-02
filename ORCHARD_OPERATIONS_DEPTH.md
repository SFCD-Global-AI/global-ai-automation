# Orchard operations depth (plan/simulation)

Grand queue increment 360, v3.2049.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `orchard_operations_depth_work` and `orchard_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_orchard_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real orchard system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never spray chemicals, cut trees or operate heavy machinery.

CLI: `automation-toolkit orchard-operations-depth`. Example: `examples/orchard_operations_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (orchard_operations_depth_work)
- Memorial Wayfinding Labels (orchard_operations_depth_work)
- Memorial Queue Labels (orchard_operations_depth_work)
- Memorial Stock Labels (orchard_operations_depth_work)
- Memorial Accessibility Labels (orchard_operations_depth_work)
- Memorial Activity Labels (orchard_operations_depth_work)
- Memorial Maintenance Labels (orchard_operations_depth_admin)
- Memorial Lost Property Labels (orchard_operations_depth_admin)
- Memorial Incident Labels (orchard_operations_depth_admin)
- Memorial Event Labels (orchard_operations_depth_admin)
- Memorial Volunteer Labels (orchard_operations_depth_admin)
- Memorial Handover Labels (orchard_operations_depth_admin)
