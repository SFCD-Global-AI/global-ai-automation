# Urban river cleanup robots (simulation/shadow)

Grand queue increment 109, v3.1798.0. Plan/simulation only, experimental; nothing real has run this.

Bank survey labels apart from cleanup-event/admin labels; never enters river current, handles chemical waste or dead wildlife, or dredges.

Domains `river_survey` and `river_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: enter_river_current, handle_chemical_waste, handle_dead_wildlife, dredge_riverbed.

CLI: `automation-toolkit urban-river-cleanup-robots` · Module: `automation_urban_river_cleanup_robots.py` · Example: `examples/urban_river_cleanup_robots_demo.py`
