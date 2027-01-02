# Tea house depth (plan/simulation)

Grand queue increment 366, v3.2055.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `tea_house_depth_work` and `tea_house_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_tea_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real tea house system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never decide allergen or food safety or serve spoiled items.

CLI: `automation-toolkit tea-house-depth`. Example: `examples/tea_house_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (tea_house_depth_work)
- Memorial Wayfinding Labels (tea_house_depth_work)
- Memorial Queue Labels (tea_house_depth_work)
- Memorial Stock Labels (tea_house_depth_work)
- Memorial Accessibility Labels (tea_house_depth_work)
- Memorial Activity Labels (tea_house_depth_work)
- Memorial Maintenance Labels (tea_house_depth_admin)
- Memorial Lost Property Labels (tea_house_depth_admin)
- Memorial Incident Labels (tea_house_depth_admin)
- Memorial Event Labels (tea_house_depth_admin)
- Memorial Volunteer Labels (tea_house_depth_admin)
- Memorial Handover Labels (tea_house_depth_admin)
