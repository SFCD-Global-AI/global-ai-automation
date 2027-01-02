# Seabird colony visitor depth (plan/simulation)

Grand queue increment 442, v3.2131.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `seabird_colony_visitor_depth_work` and `seabird_colony_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_seabird_colony_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real seabird colony visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never approach nesting birds, handle wildlife or enter restricted areas.

CLI: `automation-toolkit seabird-colony-visitor-depth`. Example: `examples/seabird_colony_visitor_depth_demo.py`.

Scenarios:
- Seabird colony visitor Intake Labels (seabird_colony_visitor_depth_work)
- Seabird colony visitor Wayfinding Labels (seabird_colony_visitor_depth_work)
- Seabird colony visitor Queue Labels (seabird_colony_visitor_depth_work)
- Seabird colony visitor Stock Labels (seabird_colony_visitor_depth_work)
- Seabird colony visitor Accessibility Labels (seabird_colony_visitor_depth_work)
- Seabird colony visitor Activity Labels (seabird_colony_visitor_depth_work)
- Seabird colony visitor Maintenance Labels (seabird_colony_visitor_depth_admin)
- Seabird colony visitor Lost Property Labels (seabird_colony_visitor_depth_admin)
- Seabird colony visitor Incident Labels (seabird_colony_visitor_depth_admin)
- Seabird colony visitor Event Labels (seabird_colony_visitor_depth_admin)
- Seabird colony visitor Volunteer Labels (seabird_colony_visitor_depth_admin)
- Seabird colony visitor Handover Labels (seabird_colony_visitor_depth_admin)
