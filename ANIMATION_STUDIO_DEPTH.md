# Animation studio depth (plan/simulation)

Grand queue increment 398, v3.2087.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `animation_studio_depth_work` and `animation_studio_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_animation_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real animation studio system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never publish client work, delete project files or collect client data.

CLI: `automation-toolkit animation-studio-depth`. Example: `examples/animation_studio_depth_demo.py`.

Scenarios:
- Animation studio Intake Labels (animation_studio_depth_work)
- Animation studio Wayfinding Labels (animation_studio_depth_work)
- Animation studio Queue Labels (animation_studio_depth_work)
- Animation studio Stock Labels (animation_studio_depth_work)
- Animation studio Accessibility Labels (animation_studio_depth_work)
- Animation studio Activity Labels (animation_studio_depth_work)
- Animation studio Maintenance Labels (animation_studio_depth_admin)
- Animation studio Lost Property Labels (animation_studio_depth_admin)
- Animation studio Incident Labels (animation_studio_depth_admin)
- Animation studio Event Labels (animation_studio_depth_admin)
- Animation studio Volunteer Labels (animation_studio_depth_admin)
- Animation studio Handover Labels (animation_studio_depth_admin)
