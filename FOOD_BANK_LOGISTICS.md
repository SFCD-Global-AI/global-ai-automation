# Food bank logistics testable categories

Grand queue increment 97, v3.1786.0. Plan/simulation only, experimental; nothing real has run this.

Donation intake, expiry-label sorting, parcel counts and cold-chain labels apart from admin labels; never serves expired food, decides food safety or eligibility, or sells donated food.

Domains `food_bank_intake` and `food_bank_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: serve_expired_food, decide_food_safety, decide_eligibility, sell_donated_food.

CLI: `automation-toolkit food-bank-logistics` · Module: `automation_food_bank_logistics.py` · Example: `examples/food_bank_logistics_demo.py`
