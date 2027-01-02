# Firefighter robots depth (plan/simulation)

Grand queue increment 316, v3.2005.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `firefighter_robots_depth_work` and `firefighter_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: enter_burning_building, enter_floodwater, hazmat_entry, treat_or_extract.

Never: enter burning building, enter floodwater, hazmat entry, treat or extract, buy/sell/pay/send/delete.

CLI: `automation-toolkit firefighter-robots-depth`. Example: `examples/firefighter_robots_depth_demo.py`.

Scenarios:
- Building Fire labels (firefighter_robots_depth_work)
- Wildfire labels (firefighter_robots_depth_work)
- Collapse labels (firefighter_robots_depth_work)
- Flood labels (firefighter_robots_depth_work)
- Landslide labels (firefighter_robots_depth_work)
- Hazmat Gas labels (firefighter_robots_depth_work)
- Vehicle Fire labels (firefighter_robots_depth_admin)
- Mountain Avalanche labels (firefighter_robots_depth_admin)
- Equipment labels (firefighter_robots_depth_admin)
- Evacuation Support labels (firefighter_robots_depth_admin)
- Incident labels (firefighter_robots_depth_admin)
- Handover labels (firefighter_robots_depth_admin)
