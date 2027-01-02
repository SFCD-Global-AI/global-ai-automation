# Park maintenance depth (plan/simulation)

Grand queue increment 343, v3.2032.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `park_maintenance_depth_work` and `park_maintenance_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_park_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real park system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit park-maintenance-depth`. Example: `examples/park_maintenance_depth_demo.py`.

Scenarios:
- Park Intake Labels (park_maintenance_depth_work)
- Park Wayfinding Labels (park_maintenance_depth_work)
- Park Queue Labels (park_maintenance_depth_work)
- Park Stock Labels (park_maintenance_depth_work)
- Park Accessibility Labels (park_maintenance_depth_work)
- Park Activity Labels (park_maintenance_depth_work)
- Park Maintenance Labels (park_maintenance_depth_admin)
- Park Lost Property Labels (park_maintenance_depth_admin)
- Park Incident Labels (park_maintenance_depth_admin)
- Park Event Labels (park_maintenance_depth_admin)
- Park Volunteer Labels (park_maintenance_depth_admin)
- Park Handover Labels (park_maintenance_depth_admin)
