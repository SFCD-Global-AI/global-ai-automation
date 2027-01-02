# Sector guide: beach (plan/simulation)

Grand queue increment 287, v3.1976.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_beach_work` and `sector_guide_beach_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: perform_water_rescue, defibrillate, enter_rip_current, treat_casualties.

Never: perform water rescue, defibrillate, enter rip current, treat casualties, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-beach`. Example: `examples/sector_guide_beach_demo.py`.

Scenarios:
- Patrol labels (sector_guide_beach_work)
- Warning labels (sector_guide_beach_work)
- Lost child labels (sector_guide_beach_work)
- Heat labels (sector_guide_beach_work)
- Gap labels (sector_guide_beach_work)
- Evidence labels (sector_guide_beach_work)
- Review labels (sector_guide_beach_admin)
- Priority labels (sector_guide_beach_admin)
- Test labels (sector_guide_beach_admin)
- Language labels (sector_guide_beach_admin)
- Accessibility labels (sector_guide_beach_admin)
- Feedback labels (sector_guide_beach_admin)
