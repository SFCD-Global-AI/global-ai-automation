# Volcano observatory visitor depth (plan/simulation)

Grand queue increment 457, v3.2146.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `volcano_observatory_visitor_depth_work` and `volcano_observatory_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_volcano_observatory_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real volcano observatory visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter exclusion zones, approach vents or issue official alerts.

CLI: `automation-toolkit volcano-observatory-visitor-depth`. Example: `examples/volcano_observatory_visitor_depth_demo.py`.

Scenarios:
- Volcano observatory visitor Intake Labels (volcano_observatory_visitor_depth_work)
- Volcano observatory visitor Wayfinding Labels (volcano_observatory_visitor_depth_work)
- Volcano observatory visitor Queue Labels (volcano_observatory_visitor_depth_work)
- Volcano observatory visitor Stock Labels (volcano_observatory_visitor_depth_work)
- Volcano observatory visitor Accessibility Labels (volcano_observatory_visitor_depth_work)
- Volcano observatory visitor Activity Labels (volcano_observatory_visitor_depth_work)
- Volcano observatory visitor Maintenance Labels (volcano_observatory_visitor_depth_admin)
- Volcano observatory visitor Lost Property Labels (volcano_observatory_visitor_depth_admin)
- Volcano observatory visitor Incident Labels (volcano_observatory_visitor_depth_admin)
- Volcano observatory visitor Event Labels (volcano_observatory_visitor_depth_admin)
- Volcano observatory visitor Volunteer Labels (volcano_observatory_visitor_depth_admin)
- Volcano observatory visitor Handover Labels (volcano_observatory_visitor_depth_admin)
