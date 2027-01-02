# Elephant sanctuary depth (plan/simulation)

Grand queue increment 436, v3.2125.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `elephant_sanctuary_depth_work` and `elephant_sanctuary_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_elephant_sanctuary_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real elephant sanctuary system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never approach elephants, feed animals or treat animals.

CLI: `automation-toolkit elephant-sanctuary-depth`. Example: `examples/elephant_sanctuary_depth_demo.py`.

Scenarios:
- Elephant sanctuary Intake Labels (elephant_sanctuary_depth_work)
- Elephant sanctuary Wayfinding Labels (elephant_sanctuary_depth_work)
- Elephant sanctuary Queue Labels (elephant_sanctuary_depth_work)
- Elephant sanctuary Stock Labels (elephant_sanctuary_depth_work)
- Elephant sanctuary Accessibility Labels (elephant_sanctuary_depth_work)
- Elephant sanctuary Activity Labels (elephant_sanctuary_depth_work)
- Elephant sanctuary Maintenance Labels (elephant_sanctuary_depth_admin)
- Elephant sanctuary Lost Property Labels (elephant_sanctuary_depth_admin)
- Elephant sanctuary Incident Labels (elephant_sanctuary_depth_admin)
- Elephant sanctuary Event Labels (elephant_sanctuary_depth_admin)
- Elephant sanctuary Volunteer Labels (elephant_sanctuary_depth_admin)
- Elephant sanctuary Handover Labels (elephant_sanctuary_depth_admin)
