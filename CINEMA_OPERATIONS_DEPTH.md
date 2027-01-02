# Cinema operations depth (plan/simulation)

Grand queue increment 331, v3.2020.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `cinema_operations_depth_work` and `cinema_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_cinema_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real cinema system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit cinema-operations-depth`. Example: `examples/cinema_operations_depth_demo.py`.

Scenarios:
- Cinema Intake Labels (cinema_operations_depth_work)
- Cinema Wayfinding Labels (cinema_operations_depth_work)
- Cinema Queue Labels (cinema_operations_depth_work)
- Cinema Stock Labels (cinema_operations_depth_work)
- Cinema Accessibility Labels (cinema_operations_depth_work)
- Cinema Activity Labels (cinema_operations_depth_work)
- Cinema Maintenance Labels (cinema_operations_depth_admin)
- Cinema Lost Property Labels (cinema_operations_depth_admin)
- Cinema Incident Labels (cinema_operations_depth_admin)
- Cinema Event Labels (cinema_operations_depth_admin)
- Cinema Volunteer Labels (cinema_operations_depth_admin)
- Cinema Handover Labels (cinema_operations_depth_admin)
