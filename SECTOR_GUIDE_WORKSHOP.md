# Sector guide: workshop (plan/simulation)

Grand queue increment 288, v3.1977.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_workshop_work` and `sector_guide_workshop_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: repair_brakes_or_steering, repair_high_voltage, certify_safety, bypass_approval_stops.

Never: repair brakes or steering, repair high voltage, certify safety, bypass approval stops, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-workshop`. Example: `examples/sector_guide_workshop_demo.py`.

Scenarios:
- Bench labels (sector_guide_workshop_work)
- Tool labels (sector_guide_workshop_work)
- Safety labels (sector_guide_workshop_work)
- Waste labels (sector_guide_workshop_work)
- Gap labels (sector_guide_workshop_work)
- Evidence labels (sector_guide_workshop_work)
- Review labels (sector_guide_workshop_admin)
- Priority labels (sector_guide_workshop_admin)
- Test labels (sector_guide_workshop_admin)
- Language labels (sector_guide_workshop_admin)
- Accessibility labels (sector_guide_workshop_admin)
- Feedback labels (sector_guide_workshop_admin)
