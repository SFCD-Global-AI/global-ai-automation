# Film studio depth (plan/simulation)

Grand queue increment 397, v3.2086.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `film_studio_depth_work` and `film_studio_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_film_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real film studio system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate rigging, pyrotechnics or vehicles or collect cast data.

CLI: `automation-toolkit film-studio-depth`. Example: `examples/film_studio_depth_demo.py`.

Scenarios:
- Film studio Intake Labels (film_studio_depth_work)
- Film studio Wayfinding Labels (film_studio_depth_work)
- Film studio Queue Labels (film_studio_depth_work)
- Film studio Stock Labels (film_studio_depth_work)
- Film studio Accessibility Labels (film_studio_depth_work)
- Film studio Activity Labels (film_studio_depth_work)
- Film studio Maintenance Labels (film_studio_depth_admin)
- Film studio Lost Property Labels (film_studio_depth_admin)
- Film studio Incident Labels (film_studio_depth_admin)
- Film studio Event Labels (film_studio_depth_admin)
- Film studio Volunteer Labels (film_studio_depth_admin)
- Film studio Handover Labels (film_studio_depth_admin)
