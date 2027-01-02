# Falconry centre depth (plan/simulation)

Grand queue increment 431, v3.2120.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `falconry_centre_depth_work` and `falconry_centre_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_falconry_centre_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real falconry centre system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle birds of prey, fly birds or treat animals.

CLI: `automation-toolkit falconry-centre-depth`. Example: `examples/falconry_centre_depth_demo.py`.

Scenarios:
- Falconry centre Intake Labels (falconry_centre_depth_work)
- Falconry centre Wayfinding Labels (falconry_centre_depth_work)
- Falconry centre Queue Labels (falconry_centre_depth_work)
- Falconry centre Stock Labels (falconry_centre_depth_work)
- Falconry centre Accessibility Labels (falconry_centre_depth_work)
- Falconry centre Activity Labels (falconry_centre_depth_work)
- Falconry centre Maintenance Labels (falconry_centre_depth_admin)
- Falconry centre Lost Property Labels (falconry_centre_depth_admin)
- Falconry centre Incident Labels (falconry_centre_depth_admin)
- Falconry centre Event Labels (falconry_centre_depth_admin)
- Falconry centre Volunteer Labels (falconry_centre_depth_admin)
- Falconry centre Handover Labels (falconry_centre_depth_admin)
