# Park maintenance robots (simulation/shadow)

Grand queue increment 105, v3.1794.0. Plan/simulation only, experimental; nothing real has run this.

Park-care survey and watering labels apart from admin labels; never cuts trees, sprays pesticide, repairs playground equipment or handles wildlife.

Domains `park_care` and `park_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: cut_trees, spray_pesticide, repair_playground_equipment, handle_wildlife.

CLI: `automation-toolkit park-maintenance-robots` · Module: `automation_park_maintenance_robots.py` · Example: `examples/park_maintenance_robots_demo.py`
