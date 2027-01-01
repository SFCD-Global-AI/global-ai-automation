# Selective collection robots (simulation/shadow)

Grand queue increment 106, v3.1795.0. Plan/simulation only, experimental; nothing real has run this.

Sorting and bin labels apart from route/admin labels; never handles hazardous or medical waste, drives a collection truck or enters a compactor.

Domains `collection_sorting` and `collection_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: handle_hazardous_waste, handle_medical_waste, drive_collection_truck, enter_compactor.

CLI: `automation-toolkit selective-collection-robots` · Module: `automation_selective_collection_robots.py` · Example: `examples/selective_collection_robots_demo.py`
