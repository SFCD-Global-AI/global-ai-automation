# Climbing gym depth (plan/simulation)

Grand queue increment 422, v3.2111.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `climbing_gym_depth_work` and `climbing_gym_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_climbing_gym_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real climbing gym system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never belay climbers, certify routes or treat injuries.

CLI: `automation-toolkit climbing-gym-depth`. Example: `examples/climbing_gym_depth_demo.py`.

Scenarios:
- Climbing gym Intake Labels (climbing_gym_depth_work)
- Climbing gym Wayfinding Labels (climbing_gym_depth_work)
- Climbing gym Queue Labels (climbing_gym_depth_work)
- Climbing gym Stock Labels (climbing_gym_depth_work)
- Climbing gym Accessibility Labels (climbing_gym_depth_work)
- Climbing gym Activity Labels (climbing_gym_depth_work)
- Climbing gym Maintenance Labels (climbing_gym_depth_admin)
- Climbing gym Lost Property Labels (climbing_gym_depth_admin)
- Climbing gym Incident Labels (climbing_gym_depth_admin)
- Climbing gym Event Labels (climbing_gym_depth_admin)
- Climbing gym Volunteer Labels (climbing_gym_depth_admin)
- Climbing gym Handover Labels (climbing_gym_depth_admin)
