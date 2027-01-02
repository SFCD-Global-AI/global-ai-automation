# Aviation museum depth (plan/simulation)

Grand queue increment 389, v3.2078.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `aviation_museum_depth_work` and `aviation_museum_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_aviation_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real aviation museum system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate aircraft, handle fuel or enter restricted airside areas.

CLI: `automation-toolkit aviation-museum-depth`. Example: `examples/aviation_museum_depth_demo.py`.

Scenarios:
- Aviation museum Intake Labels (aviation_museum_depth_work)
- Aviation museum Wayfinding Labels (aviation_museum_depth_work)
- Aviation museum Queue Labels (aviation_museum_depth_work)
- Aviation museum Stock Labels (aviation_museum_depth_work)
- Aviation museum Accessibility Labels (aviation_museum_depth_work)
- Aviation museum Activity Labels (aviation_museum_depth_work)
- Aviation museum Maintenance Labels (aviation_museum_depth_admin)
- Aviation museum Lost Property Labels (aviation_museum_depth_admin)
- Aviation museum Incident Labels (aviation_museum_depth_admin)
- Aviation museum Event Labels (aviation_museum_depth_admin)
- Aviation museum Volunteer Labels (aviation_museum_depth_admin)
- Aviation museum Handover Labels (aviation_museum_depth_admin)
