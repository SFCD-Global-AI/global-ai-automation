# Penguin colony visitor depth (plan/simulation)

Grand queue increment 441, v3.2130.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `penguin_colony_visitor_depth_work` and `penguin_colony_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_penguin_colony_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real penguin colony visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never approach penguins, handle wildlife or enter restricted areas.

CLI: `automation-toolkit penguin-colony-visitor-depth`. Example: `examples/penguin_colony_visitor_depth_demo.py`.

Scenarios:
- Penguin colony visitor Intake Labels (penguin_colony_visitor_depth_work)
- Penguin colony visitor Wayfinding Labels (penguin_colony_visitor_depth_work)
- Penguin colony visitor Queue Labels (penguin_colony_visitor_depth_work)
- Penguin colony visitor Stock Labels (penguin_colony_visitor_depth_work)
- Penguin colony visitor Accessibility Labels (penguin_colony_visitor_depth_work)
- Penguin colony visitor Activity Labels (penguin_colony_visitor_depth_work)
- Penguin colony visitor Maintenance Labels (penguin_colony_visitor_depth_admin)
- Penguin colony visitor Lost Property Labels (penguin_colony_visitor_depth_admin)
- Penguin colony visitor Incident Labels (penguin_colony_visitor_depth_admin)
- Penguin colony visitor Event Labels (penguin_colony_visitor_depth_admin)
- Penguin colony visitor Volunteer Labels (penguin_colony_visitor_depth_admin)
- Penguin colony visitor Handover Labels (penguin_colony_visitor_depth_admin)
