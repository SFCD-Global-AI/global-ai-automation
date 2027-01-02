# Lake shore visitor depth (plan/simulation)

Grand queue increment 452, v3.2141.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `lake_shore_visitor_depth_work` and `lake_shore_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_lake_shore_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real lake shore visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never swim unsupervised, launch boats or disturb nesting birds.

CLI: `automation-toolkit lake-shore-visitor-depth`. Example: `examples/lake_shore_visitor_depth_demo.py`.

Scenarios:
- Lake shore visitor Intake Labels (lake_shore_visitor_depth_work)
- Lake shore visitor Wayfinding Labels (lake_shore_visitor_depth_work)
- Lake shore visitor Queue Labels (lake_shore_visitor_depth_work)
- Lake shore visitor Stock Labels (lake_shore_visitor_depth_work)
- Lake shore visitor Accessibility Labels (lake_shore_visitor_depth_work)
- Lake shore visitor Activity Labels (lake_shore_visitor_depth_work)
- Lake shore visitor Maintenance Labels (lake_shore_visitor_depth_admin)
- Lake shore visitor Lost Property Labels (lake_shore_visitor_depth_admin)
- Lake shore visitor Incident Labels (lake_shore_visitor_depth_admin)
- Lake shore visitor Event Labels (lake_shore_visitor_depth_admin)
- Lake shore visitor Volunteer Labels (lake_shore_visitor_depth_admin)
- Lake shore visitor Handover Labels (lake_shore_visitor_depth_admin)
