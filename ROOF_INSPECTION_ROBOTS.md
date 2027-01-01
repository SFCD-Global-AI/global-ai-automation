# Roof inspection robots (simulation/shadow)

Grand queue increment 108, v3.1797.0. Plan/simulation only, experimental; nothing real has run this.

Visual survey labels apart from access/admin labels; never climbs a roof, repairs structure or wiring, or certifies roof safety.

Domains `roof_survey` and `roof_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: climb_roof, repair_roof_structure, repair_electrical_solar, certify_roof_safety.

CLI: `automation-toolkit roof-inspection-robots` · Module: `automation_roof_inspection_robots.py` · Example: `examples/roof_inspection_robots_demo.py`
