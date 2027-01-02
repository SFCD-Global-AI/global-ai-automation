# Condominium operations depth (plan/simulation)

Grand queue increment 348, v3.2037.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `condominium_operations_depth_work` and `condominium_operations_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_condominium_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real condominium system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit condominium-operations-depth`. Example: `examples/condominium_operations_depth_demo.py`.

Scenarios:
- Condominium Intake Labels (condominium_operations_depth_work)
- Condominium Wayfinding Labels (condominium_operations_depth_work)
- Condominium Queue Labels (condominium_operations_depth_work)
- Condominium Stock Labels (condominium_operations_depth_work)
- Condominium Accessibility Labels (condominium_operations_depth_work)
- Condominium Activity Labels (condominium_operations_depth_work)
- Condominium Maintenance Labels (condominium_operations_depth_admin)
- Condominium Lost Property Labels (condominium_operations_depth_admin)
- Condominium Incident Labels (condominium_operations_depth_admin)
- Condominium Event Labels (condominium_operations_depth_admin)
- Condominium Volunteer Labels (condominium_operations_depth_admin)
- Condominium Handover Labels (condominium_operations_depth_admin)
