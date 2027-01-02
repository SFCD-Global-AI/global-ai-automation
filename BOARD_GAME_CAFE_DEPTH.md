# Board game cafe depth (plan/simulation)

Grand queue increment 420, v3.2109.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `board_game_cafe_depth_work` and `board_game_cafe_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_board_game_cafe_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real board game cafe system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never decide refunds, serve food or collect customer data.

CLI: `automation-toolkit board-game-cafe-depth`. Example: `examples/board_game_cafe_depth_demo.py`.

Scenarios:
- Board game cafe Intake Labels (board_game_cafe_depth_work)
- Board game cafe Wayfinding Labels (board_game_cafe_depth_work)
- Board game cafe Queue Labels (board_game_cafe_depth_work)
- Board game cafe Stock Labels (board_game_cafe_depth_work)
- Board game cafe Accessibility Labels (board_game_cafe_depth_work)
- Board game cafe Activity Labels (board_game_cafe_depth_work)
- Board game cafe Maintenance Labels (board_game_cafe_depth_admin)
- Board game cafe Lost Property Labels (board_game_cafe_depth_admin)
- Board game cafe Incident Labels (board_game_cafe_depth_admin)
- Board game cafe Event Labels (board_game_cafe_depth_admin)
- Board game cafe Volunteer Labels (board_game_cafe_depth_admin)
- Board game cafe Handover Labels (board_game_cafe_depth_admin)
