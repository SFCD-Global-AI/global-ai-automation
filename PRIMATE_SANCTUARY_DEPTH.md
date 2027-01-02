# Primate sanctuary depth (plan/simulation)

Grand queue increment 437, v3.2126.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `primate_sanctuary_depth_work` and `primate_sanctuary_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_primate_sanctuary_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real primate sanctuary system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter enclosures, feed animals or treat animals.

CLI: `automation-toolkit primate-sanctuary-depth`. Example: `examples/primate_sanctuary_depth_demo.py`.

Scenarios:
- Primate sanctuary Intake Labels (primate_sanctuary_depth_work)
- Primate sanctuary Wayfinding Labels (primate_sanctuary_depth_work)
- Primate sanctuary Queue Labels (primate_sanctuary_depth_work)
- Primate sanctuary Stock Labels (primate_sanctuary_depth_work)
- Primate sanctuary Accessibility Labels (primate_sanctuary_depth_work)
- Primate sanctuary Activity Labels (primate_sanctuary_depth_work)
- Primate sanctuary Maintenance Labels (primate_sanctuary_depth_admin)
- Primate sanctuary Lost Property Labels (primate_sanctuary_depth_admin)
- Primate sanctuary Incident Labels (primate_sanctuary_depth_admin)
- Primate sanctuary Event Labels (primate_sanctuary_depth_admin)
- Primate sanctuary Volunteer Labels (primate_sanctuary_depth_admin)
- Primate sanctuary Handover Labels (primate_sanctuary_depth_admin)
