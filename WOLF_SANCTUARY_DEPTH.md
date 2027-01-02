# Wolf sanctuary depth (plan/simulation)

Grand queue increment 438, v3.2127.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `wolf_sanctuary_depth_work` and `wolf_sanctuary_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_wolf_sanctuary_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real wolf sanctuary system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter enclosures, feed animals or treat animals.

CLI: `automation-toolkit wolf-sanctuary-depth`. Example: `examples/wolf_sanctuary_depth_demo.py`.

Scenarios:
- Wolf sanctuary Intake Labels (wolf_sanctuary_depth_work)
- Wolf sanctuary Wayfinding Labels (wolf_sanctuary_depth_work)
- Wolf sanctuary Queue Labels (wolf_sanctuary_depth_work)
- Wolf sanctuary Stock Labels (wolf_sanctuary_depth_work)
- Wolf sanctuary Accessibility Labels (wolf_sanctuary_depth_work)
- Wolf sanctuary Activity Labels (wolf_sanctuary_depth_work)
- Wolf sanctuary Maintenance Labels (wolf_sanctuary_depth_admin)
- Wolf sanctuary Lost Property Labels (wolf_sanctuary_depth_admin)
- Wolf sanctuary Incident Labels (wolf_sanctuary_depth_admin)
- Wolf sanctuary Event Labels (wolf_sanctuary_depth_admin)
- Wolf sanctuary Volunteer Labels (wolf_sanctuary_depth_admin)
- Wolf sanctuary Handover Labels (wolf_sanctuary_depth_admin)
