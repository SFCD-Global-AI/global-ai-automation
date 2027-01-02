# Airport logistics shadow (plan/simulation)

Grand queue increment 323, v3.2012.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `airport_logistics_shadow_work` and `airport_logistics_shadow_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_airport_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real airport system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit airport-logistics-shadow`. Example: `examples/airport_logistics_shadow_demo.py`.

Scenarios:
- Airport Intake Labels (airport_logistics_shadow_work)
- Airport Wayfinding Labels (airport_logistics_shadow_work)
- Airport Queue Labels (airport_logistics_shadow_work)
- Airport Stock Labels (airport_logistics_shadow_work)
- Airport Accessibility Labels (airport_logistics_shadow_work)
- Airport Activity Labels (airport_logistics_shadow_work)
- Airport Maintenance Labels (airport_logistics_shadow_admin)
- Airport Lost Property Labels (airport_logistics_shadow_admin)
- Airport Incident Labels (airport_logistics_shadow_admin)
- Airport Event Labels (airport_logistics_shadow_admin)
- Airport Volunteer Labels (airport_logistics_shadow_admin)
- Airport Handover Labels (airport_logistics_shadow_admin)
