# Sector guide: farm (plan/simulation)

Grand queue increment 284, v3.1973.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_farm_work` and `sector_guide_farm_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: spray_pesticide, dose_fertilizer, diagnose_plant_disease, treat_animals.

Never: spray pesticide, dose fertilizer, diagnose plant disease, treat animals, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-farm`. Example: `examples/sector_guide_farm_demo.py`.

Scenarios:
- Crop labels (sector_guide_farm_work)
- Water labels (sector_guide_farm_work)
- Harvest labels (sector_guide_farm_work)
- Storage labels (sector_guide_farm_work)
- Gap labels (sector_guide_farm_work)
- Evidence labels (sector_guide_farm_work)
- Review labels (sector_guide_farm_admin)
- Priority labels (sector_guide_farm_admin)
- Test labels (sector_guide_farm_admin)
- Language labels (sector_guide_farm_admin)
- Accessibility labels (sector_guide_farm_admin)
- Feedback labels (sector_guide_farm_admin)
