# Meadow reserve depth (plan/simulation)

Grand queue increment 461, v3.2150.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `meadow_reserve_depth_work` and `meadow_reserve_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_meadow_reserve_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real meadow reserve system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never mow during nesting, spray chemicals or introduce species.

CLI: `automation-toolkit meadow-reserve-depth`. Example: `examples/meadow_reserve_depth_demo.py`.

Scenarios:
- Meadow reserve Intake Labels (meadow_reserve_depth_work)
- Meadow reserve Wayfinding Labels (meadow_reserve_depth_work)
- Meadow reserve Queue Labels (meadow_reserve_depth_work)
- Meadow reserve Stock Labels (meadow_reserve_depth_work)
- Meadow reserve Accessibility Labels (meadow_reserve_depth_work)
- Meadow reserve Activity Labels (meadow_reserve_depth_work)
- Meadow reserve Maintenance Labels (meadow_reserve_depth_admin)
- Meadow reserve Lost Property Labels (meadow_reserve_depth_admin)
- Meadow reserve Incident Labels (meadow_reserve_depth_admin)
- Meadow reserve Event Labels (meadow_reserve_depth_admin)
- Meadow reserve Volunteer Labels (meadow_reserve_depth_admin)
- Meadow reserve Handover Labels (meadow_reserve_depth_admin)
