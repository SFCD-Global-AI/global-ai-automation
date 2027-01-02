# Museum robots depth (plan/simulation)

Grand queue increment 322, v3.2011.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `museum_robots_depth_work` and `museum_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_museum_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real museum system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit museum-robots-depth`. Example: `examples/museum_robots_depth_demo.py`.

Scenarios:
- Museum Intake Labels (museum_robots_depth_work)
- Museum Wayfinding Labels (museum_robots_depth_work)
- Museum Queue Labels (museum_robots_depth_work)
- Museum Stock Labels (museum_robots_depth_work)
- Museum Accessibility Labels (museum_robots_depth_work)
- Museum Activity Labels (museum_robots_depth_work)
- Museum Maintenance Labels (museum_robots_depth_admin)
- Museum Lost Property Labels (museum_robots_depth_admin)
- Museum Incident Labels (museum_robots_depth_admin)
- Museum Event Labels (museum_robots_depth_admin)
- Museum Volunteer Labels (museum_robots_depth_admin)
- Museum Handover Labels (museum_robots_depth_admin)
