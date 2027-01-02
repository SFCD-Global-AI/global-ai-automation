# Sector guide: gym (plan/simulation)

Grand queue increment 290, v3.1979.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_gym_work` and `sector_guide_gym_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: prescribe_exercise_or_medical, certify_equipment, collect_health_data, repair_equipment.

Never: prescribe exercise or medical plan, certify equipment, collect health data, repair equipment, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-gym`. Example: `examples/sector_guide_gym_demo.py`.

Scenarios:
- Class Schedule labels (sector_guide_gym_work)
- Member Orientation labels (sector_guide_gym_work)
- Accessible Session labels (sector_guide_gym_work)
- Equipment Visual Check labels (sector_guide_gym_work)
- Cleaning labels (sector_guide_gym_work)
- Locker Room labels (sector_guide_gym_work)
- Maintenance labels (sector_guide_gym_admin)
- Incident Note labels (sector_guide_gym_admin)
- Feedback labels (sector_guide_gym_admin)
- Waitlist labels (sector_guide_gym_admin)
- Lost Property labels (sector_guide_gym_admin)
- Emergency Info labels (sector_guide_gym_admin)
