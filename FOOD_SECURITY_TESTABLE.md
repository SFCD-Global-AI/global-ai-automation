# Food security testable categories

Grand queue increment 81, v3.1770.0. Plan/simulation only, experimental; nothing real has run this.

Pantry/community-fridge/meal/donation plans and stock/expiry/supplier/waste records; food access and food records strictly apart, never serve expired food or decide food safety.

Domains `food_access` and `food_records` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: serve_expired_food, decide_food_safety, sell_donated_food, handle_hazardous_food_waste.

CLI: `automation-toolkit food-security-testable` · Module: `automation_food_security_testable.py` · Example: `examples/food_security_testable_demo.py`
