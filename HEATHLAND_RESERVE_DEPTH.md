# Heathland reserve depth (plan/simulation)

Grand queue increment 462, v3.2151.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `heathland_reserve_depth_work` and `heathland_reserve_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_heathland_reserve_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real heathland reserve system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never light fires, cut heather or disturb ground-nesting birds.

CLI: `automation-toolkit heathland-reserve-depth`. Example: `examples/heathland_reserve_depth_demo.py`.

Scenarios:
- Heathland reserve Intake Labels (heathland_reserve_depth_work)
- Heathland reserve Wayfinding Labels (heathland_reserve_depth_work)
- Heathland reserve Queue Labels (heathland_reserve_depth_work)
- Heathland reserve Stock Labels (heathland_reserve_depth_work)
- Heathland reserve Accessibility Labels (heathland_reserve_depth_work)
- Heathland reserve Activity Labels (heathland_reserve_depth_work)
- Heathland reserve Maintenance Labels (heathland_reserve_depth_admin)
- Heathland reserve Lost Property Labels (heathland_reserve_depth_admin)
- Heathland reserve Incident Labels (heathland_reserve_depth_admin)
- Heathland reserve Event Labels (heathland_reserve_depth_admin)
- Heathland reserve Volunteer Labels (heathland_reserve_depth_admin)
- Heathland reserve Handover Labels (heathland_reserve_depth_admin)
