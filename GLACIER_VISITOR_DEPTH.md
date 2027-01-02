# Glacier visitor depth (plan/simulation)

Grand queue increment 456, v3.2145.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `glacier_visitor_depth_work` and `glacier_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_glacier_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real glacier visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never walk on ice, enter crevasses or approach calving fronts.

CLI: `automation-toolkit glacier-visitor-depth`. Example: `examples/glacier_visitor_depth_demo.py`.

Scenarios:
- Glacier visitor Intake Labels (glacier_visitor_depth_work)
- Glacier visitor Wayfinding Labels (glacier_visitor_depth_work)
- Glacier visitor Queue Labels (glacier_visitor_depth_work)
- Glacier visitor Stock Labels (glacier_visitor_depth_work)
- Glacier visitor Accessibility Labels (glacier_visitor_depth_work)
- Glacier visitor Activity Labels (glacier_visitor_depth_work)
- Glacier visitor Maintenance Labels (glacier_visitor_depth_admin)
- Glacier visitor Lost Property Labels (glacier_visitor_depth_admin)
- Glacier visitor Incident Labels (glacier_visitor_depth_admin)
- Glacier visitor Event Labels (glacier_visitor_depth_admin)
- Glacier visitor Volunteer Labels (glacier_visitor_depth_admin)
- Glacier visitor Handover Labels (glacier_visitor_depth_admin)
