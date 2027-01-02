# Botanical garden depth (plan/simulation)

Grand queue increment 334, v3.2023.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `botanical_garden_depth_work` and `botanical_garden_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_botanical_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real botanical system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit botanical-garden-depth`. Example: `examples/botanical_garden_depth_demo.py`.

Scenarios:
- Botanical Intake Labels (botanical_garden_depth_work)
- Botanical Wayfinding Labels (botanical_garden_depth_work)
- Botanical Queue Labels (botanical_garden_depth_work)
- Botanical Stock Labels (botanical_garden_depth_work)
- Botanical Accessibility Labels (botanical_garden_depth_work)
- Botanical Activity Labels (botanical_garden_depth_work)
- Botanical Maintenance Labels (botanical_garden_depth_admin)
- Botanical Lost Property Labels (botanical_garden_depth_admin)
- Botanical Incident Labels (botanical_garden_depth_admin)
- Botanical Event Labels (botanical_garden_depth_admin)
- Botanical Volunteer Labels (botanical_garden_depth_admin)
- Botanical Handover Labels (botanical_garden_depth_admin)
