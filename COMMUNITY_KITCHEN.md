# Community kitchen testable categories

Grand queue increment 98, v3.1787.0. Plan/simulation only, experimental; nothing real has run this.

Meal counts, allergen-label drafts, ingredient stock and serving rosters apart from admin labels; never decides allergen safety, serves expired food or operates cooking equipment.

Domains `kitchen_service` and `kitchen_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: decide_allergen_safety, serve_expired_food, operate_commercial_oven, decide_eligibility.

CLI: `automation-toolkit community-kitchen` · Module: `automation_community_kitchen.py` · Example: `examples/community_kitchen_demo.py`
