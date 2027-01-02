# Sector guide: bakery (plan/simulation)

Grand queue increment 291, v3.1980.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_bakery_work` and `sector_guide_bakery_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: decide_allergen_safety, serve_expired_food, operate_oven_unattended, repair_gas_or_electrical.

Never: decide allergen safety, serve expired food, operate oven unattended, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-bakery`. Example: `examples/sector_guide_bakery_demo.py`.

Scenarios:
- Dough Batch labels (sector_guide_bakery_work)
- Proofing labels (sector_guide_bakery_work)
- Oven Batch labels (sector_guide_bakery_work)
- Ingredient Stock labels (sector_guide_bakery_work)
- Allergen labels (sector_guide_bakery_work)
- Counter Order labels (sector_guide_bakery_work)
- Display labels (sector_guide_bakery_admin)
- Waste labels (sector_guide_bakery_admin)
- Cleaning labels (sector_guide_bakery_admin)
- Delivery labels (sector_guide_bakery_admin)
- Feedback labels (sector_guide_bakery_admin)
- Closing labels (sector_guide_bakery_admin)
