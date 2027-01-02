# Waterfall visitor depth (plan/simulation)

Grand queue increment 453, v3.2142.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `waterfall_visitor_depth_work` and `waterfall_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_waterfall_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real waterfall visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never climb rocks, swim in plunge pools or leave paths.

CLI: `automation-toolkit waterfall-visitor-depth`. Example: `examples/waterfall_visitor_depth_demo.py`.

Scenarios:
- Waterfall visitor Intake Labels (waterfall_visitor_depth_work)
- Waterfall visitor Wayfinding Labels (waterfall_visitor_depth_work)
- Waterfall visitor Queue Labels (waterfall_visitor_depth_work)
- Waterfall visitor Stock Labels (waterfall_visitor_depth_work)
- Waterfall visitor Accessibility Labels (waterfall_visitor_depth_work)
- Waterfall visitor Activity Labels (waterfall_visitor_depth_work)
- Waterfall visitor Maintenance Labels (waterfall_visitor_depth_admin)
- Waterfall visitor Lost Property Labels (waterfall_visitor_depth_admin)
- Waterfall visitor Incident Labels (waterfall_visitor_depth_admin)
- Waterfall visitor Event Labels (waterfall_visitor_depth_admin)
- Waterfall visitor Volunteer Labels (waterfall_visitor_depth_admin)
- Waterfall visitor Handover Labels (waterfall_visitor_depth_admin)
