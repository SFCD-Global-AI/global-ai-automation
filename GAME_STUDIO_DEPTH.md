# Game studio depth (plan/simulation)

Grand queue increment 399, v3.2088.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `game_studio_depth_work` and `game_studio_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_game_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real game studio system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never publish builds, collect player data or change live services.

CLI: `automation-toolkit game-studio-depth`. Example: `examples/game_studio_depth_demo.py`.

Scenarios:
- Game studio Intake Labels (game_studio_depth_work)
- Game studio Wayfinding Labels (game_studio_depth_work)
- Game studio Queue Labels (game_studio_depth_work)
- Game studio Stock Labels (game_studio_depth_work)
- Game studio Accessibility Labels (game_studio_depth_work)
- Game studio Activity Labels (game_studio_depth_work)
- Game studio Maintenance Labels (game_studio_depth_admin)
- Game studio Lost Property Labels (game_studio_depth_admin)
- Game studio Incident Labels (game_studio_depth_admin)
- Game studio Event Labels (game_studio_depth_admin)
- Game studio Volunteer Labels (game_studio_depth_admin)
- Game studio Handover Labels (game_studio_depth_admin)
