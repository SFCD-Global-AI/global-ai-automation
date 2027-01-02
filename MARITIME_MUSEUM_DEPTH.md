# Maritime museum depth (plan/simulation)

Grand queue increment 390, v3.2079.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `maritime_museum_depth_work` and `maritime_museum_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_maritime_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real maritime museum system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never launch vessels, handle fuel or board restricted vessels.

CLI: `automation-toolkit maritime-museum-depth`. Example: `examples/maritime_museum_depth_demo.py`.

Scenarios:
- Maritime museum Intake Labels (maritime_museum_depth_work)
- Maritime museum Wayfinding Labels (maritime_museum_depth_work)
- Maritime museum Queue Labels (maritime_museum_depth_work)
- Maritime museum Stock Labels (maritime_museum_depth_work)
- Maritime museum Accessibility Labels (maritime_museum_depth_work)
- Maritime museum Activity Labels (maritime_museum_depth_work)
- Maritime museum Maintenance Labels (maritime_museum_depth_admin)
- Maritime museum Lost Property Labels (maritime_museum_depth_admin)
- Maritime museum Incident Labels (maritime_museum_depth_admin)
- Maritime museum Event Labels (maritime_museum_depth_admin)
- Maritime museum Volunteer Labels (maritime_museum_depth_admin)
- Maritime museum Handover Labels (maritime_museum_depth_admin)
