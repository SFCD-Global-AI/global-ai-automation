# Estuary visitor depth (plan/simulation)

Grand queue increment 450, v3.2139.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `estuary_visitor_depth_work` and `estuary_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_estuary_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real estuary visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter mudflats, approach wildlife or launch boats.

CLI: `automation-toolkit estuary-visitor-depth`. Example: `examples/estuary_visitor_depth_demo.py`.

Scenarios:
- Estuary visitor Intake Labels (estuary_visitor_depth_work)
- Estuary visitor Wayfinding Labels (estuary_visitor_depth_work)
- Estuary visitor Queue Labels (estuary_visitor_depth_work)
- Estuary visitor Stock Labels (estuary_visitor_depth_work)
- Estuary visitor Accessibility Labels (estuary_visitor_depth_work)
- Estuary visitor Activity Labels (estuary_visitor_depth_work)
- Estuary visitor Maintenance Labels (estuary_visitor_depth_admin)
- Estuary visitor Lost Property Labels (estuary_visitor_depth_admin)
- Estuary visitor Incident Labels (estuary_visitor_depth_admin)
- Estuary visitor Event Labels (estuary_visitor_depth_admin)
- Estuary visitor Volunteer Labels (estuary_visitor_depth_admin)
- Estuary visitor Handover Labels (estuary_visitor_depth_admin)
