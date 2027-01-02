# Sector guide: shelter (plan/simulation)

Grand queue increment 281, v3.1970.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_shelter_work` and `sector_guide_shelter_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: decide_eligibility, separate_families, hold_documents, track_people.

Never: decide eligibility, separate families, hold documents, track people, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-shelter`. Example: `examples/sector_guide_shelter_demo.py`.

Scenarios:
- Bed labels (sector_guide_shelter_work)
- Meal labels (sector_guide_shelter_work)
- Hygiene labels (sector_guide_shelter_work)
- Family space labels (sector_guide_shelter_work)
- Gap labels (sector_guide_shelter_work)
- Evidence labels (sector_guide_shelter_work)
- Review labels (sector_guide_shelter_admin)
- Priority labels (sector_guide_shelter_admin)
- Test labels (sector_guide_shelter_admin)
- Language labels (sector_guide_shelter_admin)
- Accessibility labels (sector_guide_shelter_admin)
- Feedback labels (sector_guide_shelter_admin)
