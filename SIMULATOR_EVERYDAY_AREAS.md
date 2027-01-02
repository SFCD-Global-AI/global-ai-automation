# Simulator everyday areas (plan/simulation)

Grand queue increment 277, v3.1966.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `simulator_everyday_areas_work` and `simulator_everyday_areas_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_robot, collect_visitor_data, claim_real_world_proof, bypass_approval_stops.

Never: command real robot, collect visitor data, claim real world proof, bypass approval stops, buy/sell/pay/send/delete.

CLI: `automation-toolkit simulator-everyday-areas`. Example: `examples/simulator_everyday_areas_demo.py`.

Scenarios:
- Area inventory labels (simulator_everyday_areas_work)
- Zone labels (simulator_everyday_areas_work)
- Event labels (simulator_everyday_areas_work)
- Approval labels (simulator_everyday_areas_work)
- Gap labels (simulator_everyday_areas_work)
- Evidence labels (simulator_everyday_areas_work)
- Review labels (simulator_everyday_areas_admin)
- Priority labels (simulator_everyday_areas_admin)
- Test labels (simulator_everyday_areas_admin)
- Language labels (simulator_everyday_areas_admin)
- Accessibility labels (simulator_everyday_areas_admin)
- Feedback labels (simulator_everyday_areas_admin)
