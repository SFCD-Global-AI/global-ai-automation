# Pet care robots depth (plan/simulation)

Grand queue increment 318, v3.2007.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `pet_care_robots_depth_work` and `pet_care_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: diagnose_pet, medicate_pet, decide_food_or_dose, punish_or_restrain_pet.

Never: diagnose pet, medicate pet, decide food or dose, punish or restrain pet, buy/sell/pay/send/delete.

CLI: `automation-toolkit pet-care-robots-depth`. Example: `examples/pet_care_robots_depth_demo.py`.

Scenarios:
- Feeding Reminder labels (pet_care_robots_depth_work)
- Walk labels (pet_care_robots_depth_work)
- Play Enrichment labels (pet_care_robots_depth_work)
- Hygiene labels (pet_care_robots_depth_work)
- Vet Prep labels (pet_care_robots_depth_work)
- Vaccine Reminder labels (pet_care_robots_depth_work)
- Observation Log labels (pet_care_robots_depth_admin)
- Travel Checklist labels (pet_care_robots_depth_admin)
- Lost Pet labels (pet_care_robots_depth_admin)
- Accessibility labels (pet_care_robots_depth_admin)
- Incident labels (pet_care_robots_depth_admin)
- Handover labels (pet_care_robots_depth_admin)
