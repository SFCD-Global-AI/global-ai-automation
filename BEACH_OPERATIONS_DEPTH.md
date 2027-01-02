# Beach operations depth (plan/simulation)

Grand queue increment 371, v3.2060.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `beach_operations_depth_work` and `beach_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_beach_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real beach system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; lifeguards responsible, beach only; never rescue, defibrillate or enter surf or rip currents.

CLI: `automation-toolkit beach-operations-depth`. Example: `examples/beach_operations_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (beach_operations_depth_work)
- Memorial Wayfinding Labels (beach_operations_depth_work)
- Memorial Queue Labels (beach_operations_depth_work)
- Memorial Stock Labels (beach_operations_depth_work)
- Memorial Accessibility Labels (beach_operations_depth_work)
- Memorial Activity Labels (beach_operations_depth_work)
- Memorial Maintenance Labels (beach_operations_depth_admin)
- Memorial Lost Property Labels (beach_operations_depth_admin)
- Memorial Incident Labels (beach_operations_depth_admin)
- Memorial Event Labels (beach_operations_depth_admin)
- Memorial Volunteer Labels (beach_operations_depth_admin)
- Memorial Handover Labels (beach_operations_depth_admin)
