# Sand dune reserve depth (plan/simulation)

Grand queue increment 448, v3.2137.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sand_dune_reserve_depth_work` and `sand_dune_reserve_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_sand_dune_reserve_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real sand dune reserve system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never drive on dunes, remove plants or enter restricted areas.

CLI: `automation-toolkit sand-dune-reserve-depth`. Example: `examples/sand_dune_reserve_depth_demo.py`.

Scenarios:
- Sand dune reserve Intake Labels (sand_dune_reserve_depth_work)
- Sand dune reserve Wayfinding Labels (sand_dune_reserve_depth_work)
- Sand dune reserve Queue Labels (sand_dune_reserve_depth_work)
- Sand dune reserve Stock Labels (sand_dune_reserve_depth_work)
- Sand dune reserve Accessibility Labels (sand_dune_reserve_depth_work)
- Sand dune reserve Activity Labels (sand_dune_reserve_depth_work)
- Sand dune reserve Maintenance Labels (sand_dune_reserve_depth_admin)
- Sand dune reserve Lost Property Labels (sand_dune_reserve_depth_admin)
- Sand dune reserve Incident Labels (sand_dune_reserve_depth_admin)
- Sand dune reserve Event Labels (sand_dune_reserve_depth_admin)
- Sand dune reserve Volunteer Labels (sand_dune_reserve_depth_admin)
- Sand dune reserve Handover Labels (sand_dune_reserve_depth_admin)
