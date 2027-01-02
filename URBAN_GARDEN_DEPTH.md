# Urban garden depth (plan/simulation)

Grand queue increment 338, v3.2027.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `urban_garden_depth_work` and `urban_garden_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_urban_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real urban system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit urban-garden-depth`. Example: `examples/urban_garden_depth_demo.py`.

Scenarios:
- Urban Intake Labels (urban_garden_depth_work)
- Urban Wayfinding Labels (urban_garden_depth_work)
- Urban Queue Labels (urban_garden_depth_work)
- Urban Stock Labels (urban_garden_depth_work)
- Urban Accessibility Labels (urban_garden_depth_work)
- Urban Activity Labels (urban_garden_depth_work)
- Urban Maintenance Labels (urban_garden_depth_admin)
- Urban Lost Property Labels (urban_garden_depth_admin)
- Urban Incident Labels (urban_garden_depth_admin)
- Urban Event Labels (urban_garden_depth_admin)
- Urban Volunteer Labels (urban_garden_depth_admin)
- Urban Handover Labels (urban_garden_depth_admin)
