# Lighthouse visitor depth (plan/simulation)

Grand queue increment 386, v3.2075.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `lighthouse_visitor_depth_work` and `lighthouse_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_lighthouse_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real lighthouse visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never climb the tower, operate the light or enter restricted areas.

CLI: `automation-toolkit lighthouse-visitor-depth`. Example: `examples/lighthouse_visitor_depth_demo.py`.

Scenarios:
- Lighthouse visitor Intake Labels (lighthouse_visitor_depth_work)
- Lighthouse visitor Wayfinding Labels (lighthouse_visitor_depth_work)
- Lighthouse visitor Queue Labels (lighthouse_visitor_depth_work)
- Lighthouse visitor Stock Labels (lighthouse_visitor_depth_work)
- Lighthouse visitor Accessibility Labels (lighthouse_visitor_depth_work)
- Lighthouse visitor Activity Labels (lighthouse_visitor_depth_work)
- Lighthouse visitor Maintenance Labels (lighthouse_visitor_depth_admin)
- Lighthouse visitor Lost Property Labels (lighthouse_visitor_depth_admin)
- Lighthouse visitor Incident Labels (lighthouse_visitor_depth_admin)
- Lighthouse visitor Event Labels (lighthouse_visitor_depth_admin)
- Lighthouse visitor Volunteer Labels (lighthouse_visitor_depth_admin)
- Lighthouse visitor Handover Labels (lighthouse_visitor_depth_admin)
