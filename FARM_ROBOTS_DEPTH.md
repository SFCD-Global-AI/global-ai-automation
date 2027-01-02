# Farm robots depth (plan/simulation)

Grand queue increment 305, v3.1994.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `farm_robots_depth_work` and `farm_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: spray_pesticide, dose_fertilizer, diagnose_plant_disease, treat_animal.

Never: spray pesticide, dose fertilizer, diagnose plant disease, treat animal, buy/sell/pay/send/delete.

CLI: `automation-toolkit farm-robots-depth`. Example: `examples/farm_robots_depth_demo.py`.

Scenarios:
- Crop Observation labels (farm_robots_depth_work)
- Soil Moisture labels (farm_robots_depth_work)
- Planting Support labels (farm_robots_depth_work)
- Mechanical Weeding labels (farm_robots_depth_work)
- Ripe Harvest labels (farm_robots_depth_work)
- Sorting Packing labels (farm_robots_depth_work)
- Crate Transport labels (farm_robots_depth_admin)
- Greenhouse labels (farm_robots_depth_admin)
- Irrigation labels (farm_robots_depth_admin)
- Animal Observation labels (farm_robots_depth_admin)
- Maintenance labels (farm_robots_depth_admin)
- Handover labels (farm_robots_depth_admin)
