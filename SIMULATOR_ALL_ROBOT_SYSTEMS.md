# Simulator all robot systems (plan/simulation)

Grand queue increment 276, v3.1965.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `simulator_all_robot_systems_work` and `simulator_all_robot_systems_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_robot, collect_visitor_data, claim_real_world_proof, bypass_approval_stops.

Never: command real robot, collect visitor data, claim real world proof, bypass approval stops, buy/sell/pay/send/delete.

CLI: `automation-toolkit simulator-all-robot-systems`. Example: `examples/simulator_all_robot_systems_demo.py`.

Scenarios:
- System inventory labels (simulator_all_robot_systems_work)
- Zone labels (simulator_all_robot_systems_work)
- Event labels (simulator_all_robot_systems_work)
- Approval labels (simulator_all_robot_systems_work)
- Gap labels (simulator_all_robot_systems_work)
- Evidence labels (simulator_all_robot_systems_work)
- Review labels (simulator_all_robot_systems_admin)
- Priority labels (simulator_all_robot_systems_admin)
- Test labels (simulator_all_robot_systems_admin)
- Language labels (simulator_all_robot_systems_admin)
- Accessibility labels (simulator_all_robot_systems_admin)
- Feedback labels (simulator_all_robot_systems_admin)
