# Marine mammal sanctuary depth (plan/simulation)

Grand queue increment 435, v3.2124.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `marine_mammal_sanctuary_depth_work` and `marine_mammal_sanctuary_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_marine_mammal_sanctuary_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real marine mammal sanctuary system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter enclosures, feed animals or treat animals.

CLI: `automation-toolkit marine-mammal-sanctuary-depth`. Example: `examples/marine_mammal_sanctuary_depth_demo.py`.

Scenarios:
- Marine mammal sanctuary Intake Labels (marine_mammal_sanctuary_depth_work)
- Marine mammal sanctuary Wayfinding Labels (marine_mammal_sanctuary_depth_work)
- Marine mammal sanctuary Queue Labels (marine_mammal_sanctuary_depth_work)
- Marine mammal sanctuary Stock Labels (marine_mammal_sanctuary_depth_work)
- Marine mammal sanctuary Accessibility Labels (marine_mammal_sanctuary_depth_work)
- Marine mammal sanctuary Activity Labels (marine_mammal_sanctuary_depth_work)
- Marine mammal sanctuary Maintenance Labels (marine_mammal_sanctuary_depth_admin)
- Marine mammal sanctuary Lost Property Labels (marine_mammal_sanctuary_depth_admin)
- Marine mammal sanctuary Incident Labels (marine_mammal_sanctuary_depth_admin)
- Marine mammal sanctuary Event Labels (marine_mammal_sanctuary_depth_admin)
- Marine mammal sanctuary Volunteer Labels (marine_mammal_sanctuary_depth_admin)
- Marine mammal sanctuary Handover Labels (marine_mammal_sanctuary_depth_admin)
