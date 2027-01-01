# Water and sanitation at home testable categories

Grand queue increment 89, v3.1778.0. Plan/simulation only, experimental; nothing real has run this.

Safe-water storage, handwashing, filter-change reminders and leak labels apart from sanitation/septic labels; never declares water safe, doses chemicals or enters septic/confined spaces.

Domains `safe_water` and `sanitation` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: declare_water_safe, dose_water_chemicals, enter_septic_tank, repair_plumbing_pressure.

CLI: `automation-toolkit water-sanitation-home` · Module: `automation_water_sanitation_home.py` · Example: `examples/water_sanitation_home_demo.py`
