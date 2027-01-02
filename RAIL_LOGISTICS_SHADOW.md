# Rail logistics shadow (plan/simulation)

Grand queue increment 325, v3.2014.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `rail_logistics_shadow_work` and `rail_logistics_shadow_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_rail_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real rail system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit rail-logistics-shadow`. Example: `examples/rail_logistics_shadow_demo.py`.

Scenarios:
- Rail Intake Labels (rail_logistics_shadow_work)
- Rail Wayfinding Labels (rail_logistics_shadow_work)
- Rail Queue Labels (rail_logistics_shadow_work)
- Rail Stock Labels (rail_logistics_shadow_work)
- Rail Accessibility Labels (rail_logistics_shadow_work)
- Rail Activity Labels (rail_logistics_shadow_work)
- Rail Maintenance Labels (rail_logistics_shadow_admin)
- Rail Lost Property Labels (rail_logistics_shadow_admin)
- Rail Incident Labels (rail_logistics_shadow_admin)
- Rail Event Labels (rail_logistics_shadow_admin)
- Rail Volunteer Labels (rail_logistics_shadow_admin)
- Rail Handover Labels (rail_logistics_shadow_admin)
