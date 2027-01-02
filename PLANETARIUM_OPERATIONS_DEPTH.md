# Planetarium operations depth (plan/simulation)

Grand queue increment 378, v3.2067.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `planetarium_operations_depth_work` and `planetarium_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_planetarium_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real planetarium system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never collect visitor data or decide refunds.

CLI: `automation-toolkit planetarium-operations-depth`. Example: `examples/planetarium_operations_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (planetarium_operations_depth_work)
- Memorial Wayfinding Labels (planetarium_operations_depth_work)
- Memorial Queue Labels (planetarium_operations_depth_work)
- Memorial Stock Labels (planetarium_operations_depth_work)
- Memorial Accessibility Labels (planetarium_operations_depth_work)
- Memorial Activity Labels (planetarium_operations_depth_work)
- Memorial Maintenance Labels (planetarium_operations_depth_admin)
- Memorial Lost Property Labels (planetarium_operations_depth_admin)
- Memorial Incident Labels (planetarium_operations_depth_admin)
- Memorial Event Labels (planetarium_operations_depth_admin)
- Memorial Volunteer Labels (planetarium_operations_depth_admin)
- Memorial Handover Labels (planetarium_operations_depth_admin)
