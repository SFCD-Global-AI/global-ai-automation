# Textile mill heritage depth (plan/simulation)

Grand queue increment 391, v3.2080.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `textile_mill_heritage_depth_work` and `textile_mill_heritage_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_textile_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real textile mill heritage system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate looms, handle dyes or repair mill machinery.

CLI: `automation-toolkit textile-mill-heritage-depth`. Example: `examples/textile_mill_heritage_depth_demo.py`.

Scenarios:
- Textile mill heritage Intake Labels (textile_mill_heritage_depth_work)
- Textile mill heritage Wayfinding Labels (textile_mill_heritage_depth_work)
- Textile mill heritage Queue Labels (textile_mill_heritage_depth_work)
- Textile mill heritage Stock Labels (textile_mill_heritage_depth_work)
- Textile mill heritage Accessibility Labels (textile_mill_heritage_depth_work)
- Textile mill heritage Activity Labels (textile_mill_heritage_depth_work)
- Textile mill heritage Maintenance Labels (textile_mill_heritage_depth_admin)
- Textile mill heritage Lost Property Labels (textile_mill_heritage_depth_admin)
- Textile mill heritage Incident Labels (textile_mill_heritage_depth_admin)
- Textile mill heritage Event Labels (textile_mill_heritage_depth_admin)
- Textile mill heritage Volunteer Labels (textile_mill_heritage_depth_admin)
- Textile mill heritage Handover Labels (textile_mill_heritage_depth_admin)
