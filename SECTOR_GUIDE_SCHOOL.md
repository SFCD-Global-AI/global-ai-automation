# Sector guide: school (plan/simulation)

Grand queue increment 283, v3.1972.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_school_work` and `sector_guide_school_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: grade_or_discipline, supervise_children_alone, collect_child_data, decide_safeguarding_case.

Never: grade or discipline, supervise children alone, collect child data, decide safeguarding case, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-school`. Example: `examples/sector_guide_school_demo.py`.

Scenarios:
- Classroom labels (sector_guide_school_work)
- Reading labels (sector_guide_school_work)
- Language labels (sector_guide_school_work)
- Accessibility labels (sector_guide_school_work)
- Gap labels (sector_guide_school_work)
- Evidence labels (sector_guide_school_work)
- Review labels (sector_guide_school_admin)
- Priority labels (sector_guide_school_admin)
- Test labels (sector_guide_school_admin)
- Language labels (sector_guide_school_admin)
- Accessibility labels (sector_guide_school_admin)
- Feedback labels (sector_guide_school_admin)
