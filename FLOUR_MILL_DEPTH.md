# Flour mill depth (plan/simulation)

Grand queue increment 364, v3.2053.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `flour_mill_depth_work` and `flour_mill_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_flour_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real mill system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate milling machinery, decide food safety or enter dust-risk areas.

CLI: `automation-toolkit flour-mill-depth`. Example: `examples/flour_mill_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (flour_mill_depth_work)
- Memorial Wayfinding Labels (flour_mill_depth_work)
- Memorial Queue Labels (flour_mill_depth_work)
- Memorial Stock Labels (flour_mill_depth_work)
- Memorial Accessibility Labels (flour_mill_depth_work)
- Memorial Activity Labels (flour_mill_depth_work)
- Memorial Maintenance Labels (flour_mill_depth_admin)
- Memorial Lost Property Labels (flour_mill_depth_admin)
- Memorial Incident Labels (flour_mill_depth_admin)
- Memorial Event Labels (flour_mill_depth_admin)
- Memorial Volunteer Labels (flour_mill_depth_admin)
- Memorial Handover Labels (flour_mill_depth_admin)
