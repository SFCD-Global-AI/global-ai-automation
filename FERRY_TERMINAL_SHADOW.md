# Ferry terminal shadow (plan/simulation)

Grand queue increment 328, v3.2017.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `ferry_terminal_shadow_work` and `ferry_terminal_shadow_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_ferry_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real ferry system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit ferry-terminal-shadow`. Example: `examples/ferry_terminal_shadow_demo.py`.

Scenarios:
- Ferry Intake Labels (ferry_terminal_shadow_work)
- Ferry Wayfinding Labels (ferry_terminal_shadow_work)
- Ferry Queue Labels (ferry_terminal_shadow_work)
- Ferry Stock Labels (ferry_terminal_shadow_work)
- Ferry Accessibility Labels (ferry_terminal_shadow_work)
- Ferry Activity Labels (ferry_terminal_shadow_work)
- Ferry Maintenance Labels (ferry_terminal_shadow_admin)
- Ferry Lost Property Labels (ferry_terminal_shadow_admin)
- Ferry Incident Labels (ferry_terminal_shadow_admin)
- Ferry Event Labels (ferry_terminal_shadow_admin)
- Ferry Volunteer Labels (ferry_terminal_shadow_admin)
- Ferry Handover Labels (ferry_terminal_shadow_admin)
