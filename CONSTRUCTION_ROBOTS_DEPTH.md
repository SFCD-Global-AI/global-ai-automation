# Construction robots depth (plan/simulation)

Grand queue increment 314, v3.2003.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `construction_robots_depth_work` and `construction_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: structural_work, electrical_work, work_at_height, operate_crane_or_excavation.

Never: structural work, electrical work, work at height, operate crane or excavation, buy/sell/pay/send/delete.

CLI: `automation-toolkit construction-robots-depth`. Example: `examples/construction_robots_depth_demo.py`.

Scenarios:
- Site Assistant labels (construction_robots_depth_work)
- Block Laying labels (construction_robots_depth_work)
- Concrete Printing labels (construction_robots_depth_work)
- Rebar labels (construction_robots_depth_work)
- Earthworks labels (construction_robots_depth_work)
- Painting labels (construction_robots_depth_work)
- Material Transport labels (construction_robots_depth_admin)
- Surveying labels (construction_robots_depth_admin)
- Drone Inspection labels (construction_robots_depth_admin)
- Cleanup labels (construction_robots_depth_admin)
- Incident labels (construction_robots_depth_admin)
- Handover labels (construction_robots_depth_admin)
