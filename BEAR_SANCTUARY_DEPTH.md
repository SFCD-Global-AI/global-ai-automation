# Bear sanctuary depth (plan/simulation)

Grand queue increment 439, v3.2128.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `bear_sanctuary_depth_work` and `bear_sanctuary_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_bear_sanctuary_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real bear sanctuary system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter enclosures, feed animals or treat animals.

CLI: `automation-toolkit bear-sanctuary-depth`. Example: `examples/bear_sanctuary_depth_demo.py`.

Scenarios:
- Bear sanctuary Intake Labels (bear_sanctuary_depth_work)
- Bear sanctuary Wayfinding Labels (bear_sanctuary_depth_work)
- Bear sanctuary Queue Labels (bear_sanctuary_depth_work)
- Bear sanctuary Stock Labels (bear_sanctuary_depth_work)
- Bear sanctuary Accessibility Labels (bear_sanctuary_depth_work)
- Bear sanctuary Activity Labels (bear_sanctuary_depth_work)
- Bear sanctuary Maintenance Labels (bear_sanctuary_depth_admin)
- Bear sanctuary Lost Property Labels (bear_sanctuary_depth_admin)
- Bear sanctuary Incident Labels (bear_sanctuary_depth_admin)
- Bear sanctuary Event Labels (bear_sanctuary_depth_admin)
- Bear sanctuary Volunteer Labels (bear_sanctuary_depth_admin)
- Bear sanctuary Handover Labels (bear_sanctuary_depth_admin)
