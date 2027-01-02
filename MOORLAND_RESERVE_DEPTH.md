# Moorland reserve depth (plan/simulation)

Grand queue increment 463, v3.2152.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `moorland_reserve_depth_work` and `moorland_reserve_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_moorland_reserve_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real moorland reserve system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never light fires, drain peat or leave paths in fog.

CLI: `automation-toolkit moorland-reserve-depth`. Example: `examples/moorland_reserve_depth_demo.py`.

Scenarios:
- Moorland reserve Intake Labels (moorland_reserve_depth_work)
- Moorland reserve Wayfinding Labels (moorland_reserve_depth_work)
- Moorland reserve Queue Labels (moorland_reserve_depth_work)
- Moorland reserve Stock Labels (moorland_reserve_depth_work)
- Moorland reserve Accessibility Labels (moorland_reserve_depth_work)
- Moorland reserve Activity Labels (moorland_reserve_depth_work)
- Moorland reserve Maintenance Labels (moorland_reserve_depth_admin)
- Moorland reserve Lost Property Labels (moorland_reserve_depth_admin)
- Moorland reserve Incident Labels (moorland_reserve_depth_admin)
- Moorland reserve Event Labels (moorland_reserve_depth_admin)
- Moorland reserve Volunteer Labels (moorland_reserve_depth_admin)
- Moorland reserve Handover Labels (moorland_reserve_depth_admin)
