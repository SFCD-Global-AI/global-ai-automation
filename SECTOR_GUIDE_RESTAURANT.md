# Sector guide: restaurant (plan/simulation)

Grand queue increment 292, v3.1981.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_restaurant_work` and `sector_guide_restaurant_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: decide_allergen_safety, serve_expired_food, collect_customer_data, repair_gas_or_electrical.

Never: decide allergen safety, serve expired food, collect customer data, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-restaurant`. Example: `examples/sector_guide_restaurant_demo.py`.

Scenarios:
- Reservation labels (sector_guide_restaurant_work)
- Table labels (sector_guide_restaurant_work)
- Allergen Draft labels (sector_guide_restaurant_work)
- Menu labels (sector_guide_restaurant_work)
- Kitchen Prep labels (sector_guide_restaurant_work)
- Temperature Declared labels (sector_guide_restaurant_work)
- Stock labels (sector_guide_restaurant_admin)
- Cleaning labels (sector_guide_restaurant_admin)
- Feedback labels (sector_guide_restaurant_admin)
- Takeaway labels (sector_guide_restaurant_admin)
- Waste labels (sector_guide_restaurant_admin)
- Closing labels (sector_guide_restaurant_admin)
