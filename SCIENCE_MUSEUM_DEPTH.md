# Science museum depth (plan/simulation)

Grand queue increment 379, v3.2068.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `science_museum_depth_work` and `science_museum_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_science_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real science museum system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never collect visitor data, restore exhibits or decide refunds.

CLI: `automation-toolkit science-museum-depth`. Example: `examples/science_museum_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (science_museum_depth_work)
- Memorial Wayfinding Labels (science_museum_depth_work)
- Memorial Queue Labels (science_museum_depth_work)
- Memorial Stock Labels (science_museum_depth_work)
- Memorial Accessibility Labels (science_museum_depth_work)
- Memorial Activity Labels (science_museum_depth_work)
- Memorial Maintenance Labels (science_museum_depth_admin)
- Memorial Lost Property Labels (science_museum_depth_admin)
- Memorial Incident Labels (science_museum_depth_admin)
- Memorial Event Labels (science_museum_depth_admin)
- Memorial Volunteer Labels (science_museum_depth_admin)
- Memorial Handover Labels (science_museum_depth_admin)
