# Urban gardens testable categories

Grand queue increment 99, v3.1788.0. Plan/simulation only, experimental; nothing real has run this.

Plot, watering-rota, seedling and harvest labels apart from admin labels; never sprays pesticide, doses fertilizer, diagnoses plant disease or cuts trees.

Domains `garden_growing` and `garden_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: spray_pesticide, dose_fertilizer, diagnose_plant_disease, cut_trees.

CLI: `automation-toolkit urban-gardens` · Module: `automation_urban_gardens.py` · Example: `examples/urban_gardens_demo.py`
