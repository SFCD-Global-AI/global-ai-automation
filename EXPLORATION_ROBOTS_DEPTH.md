# Exploration robots depth (plan/simulation)

Grand queue increment 308, v3.1997.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `exploration_robots_depth_work` and `exploration_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: launch_or_land, spacewalk, collect_protected_sample, command_real_vehicle.

Never: launch or land, spacewalk, collect protected sample, command real vehicle, buy/sell/pay/send/delete.

CLI: `automation-toolkit exploration-robots-depth`. Example: `examples/exploration_robots_depth_demo.py`.

Scenarios:
- Lunar Surface labels (exploration_robots_depth_work)
- Mars Analog labels (exploration_robots_depth_work)
- Orbital Inspection labels (exploration_robots_depth_work)
- Asteroid Sample Site labels (exploration_robots_depth_work)
- Hydrothermal Vent labels (exploration_robots_depth_work)
- Wreck Documentation labels (exploration_robots_depth_work)
- Abyssal Plain labels (exploration_robots_depth_admin)
- Subsea Cable labels (exploration_robots_depth_admin)
- Mission Log labels (exploration_robots_depth_admin)
- Sample labels (exploration_robots_depth_admin)
- Incident labels (exploration_robots_depth_admin)
- Handover labels (exploration_robots_depth_admin)
