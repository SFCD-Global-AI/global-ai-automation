# Sewer robots depth (plan/simulation)

Grand queue increment 307, v3.1996.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sewer_robots_depth_work` and `sewer_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: enter_confined_space, high_pressure_jet, handle_raw_sewage, excavate_or_repair_pump.

Never: enter confined space, use high-pressure jet, handle raw sewage, excavate or repair pump, buy/sell/pay/send/delete.

CLI: `automation-toolkit sewer-robots-depth`. Example: `examples/sewer_robots_depth_demo.py`.

Scenarios:
- Grate Blockage labels (sewer_robots_depth_work)
- Storm Pipe Camera labels (sewer_robots_depth_work)
- Sewer Blockage labels (sewer_robots_depth_work)
- Home Backflow labels (sewer_robots_depth_work)
- Grease Trap labels (sewer_robots_depth_work)
- Manhole No Entry labels (sewer_robots_depth_work)
- Flood Precheck labels (sewer_robots_depth_admin)
- Post Flood labels (sewer_robots_depth_admin)
- Gas Sensor Surface labels (sewer_robots_depth_admin)
- Flow labels (sewer_robots_depth_admin)
- Waste Handover labels (sewer_robots_depth_admin)
- Incident labels (sewer_robots_depth_admin)
