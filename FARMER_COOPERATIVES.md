# Farmer cooperatives (plan/simulation)

Grand queue increment 134, v3.1823.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `farm_production` and `coop_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: spray_pesticide, decide_fertilizer_dose, diagnose_plant_disease, sell_member_crop_without_consent.

Never: spray pesticide, decide fertilizer dose, diagnose plant disease, sell member crop without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit farmer-cooperatives`. Example: `examples/farmer_cooperatives_demo.py`.

Scenarios:
- Planting Labels (farm_production)
- Water Rota Labels (farm_production)
- Harvest Labels (farm_production)
- Storage Labels (farm_production)
- Transport Labels (farm_production)
- Market Labels (farm_production)
- Membership Labels (coop_admin)
- Meeting Labels (coop_admin)
- Tools Labels (coop_admin)
- Training Labels (coop_admin)
- Sales Record Labels (coop_admin)
- Feedback Labels (coop_admin)
