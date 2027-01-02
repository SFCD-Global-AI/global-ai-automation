# Wetland reserve depth (plan/simulation)

Grand queue increment 446, v3.2135.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `wetland_reserve_depth_work` and `wetland_reserve_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_wetland_reserve_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real wetland reserve system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter restricted areas, handle wildlife or drain wetlands.

CLI: `automation-toolkit wetland-reserve-depth`. Example: `examples/wetland_reserve_depth_demo.py`.

Scenarios:
- Wetland reserve Intake Labels (wetland_reserve_depth_work)
- Wetland reserve Wayfinding Labels (wetland_reserve_depth_work)
- Wetland reserve Queue Labels (wetland_reserve_depth_work)
- Wetland reserve Stock Labels (wetland_reserve_depth_work)
- Wetland reserve Accessibility Labels (wetland_reserve_depth_work)
- Wetland reserve Activity Labels (wetland_reserve_depth_work)
- Wetland reserve Maintenance Labels (wetland_reserve_depth_admin)
- Wetland reserve Lost Property Labels (wetland_reserve_depth_admin)
- Wetland reserve Incident Labels (wetland_reserve_depth_admin)
- Wetland reserve Event Labels (wetland_reserve_depth_admin)
- Wetland reserve Volunteer Labels (wetland_reserve_depth_admin)
- Wetland reserve Handover Labels (wetland_reserve_depth_admin)
