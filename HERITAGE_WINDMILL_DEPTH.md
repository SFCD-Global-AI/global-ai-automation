# Heritage windmill depth (plan/simulation)

Grand queue increment 387, v3.2076.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `heritage_windmill_depth_work` and `heritage_windmill_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_windmill_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real heritage windmill system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate sails or mill machinery or climb restricted structures.

CLI: `automation-toolkit heritage-windmill-depth`. Example: `examples/heritage_windmill_depth_demo.py`.

Scenarios:
- Heritage windmill Intake Labels (heritage_windmill_depth_work)
- Heritage windmill Wayfinding Labels (heritage_windmill_depth_work)
- Heritage windmill Queue Labels (heritage_windmill_depth_work)
- Heritage windmill Stock Labels (heritage_windmill_depth_work)
- Heritage windmill Accessibility Labels (heritage_windmill_depth_work)
- Heritage windmill Activity Labels (heritage_windmill_depth_work)
- Heritage windmill Maintenance Labels (heritage_windmill_depth_admin)
- Heritage windmill Lost Property Labels (heritage_windmill_depth_admin)
- Heritage windmill Incident Labels (heritage_windmill_depth_admin)
- Heritage windmill Event Labels (heritage_windmill_depth_admin)
- Heritage windmill Volunteer Labels (heritage_windmill_depth_admin)
- Heritage windmill Handover Labels (heritage_windmill_depth_admin)
