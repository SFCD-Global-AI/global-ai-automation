# Sector guide: library (plan/simulation)

Grand queue increment 282, v3.1971.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_library_work` and `sector_guide_library_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: censor_books, track_readers, supervise_children_alone, collect_reader_data.

Never: censor books, track readers, supervise children alone, collect reader data, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-library`. Example: `examples/sector_guide_library_demo.py`.

Scenarios:
- Shelf labels (sector_guide_library_work)
- Loan labels (sector_guide_library_work)
- Reading room labels (sector_guide_library_work)
- Accessibility labels (sector_guide_library_work)
- Gap labels (sector_guide_library_work)
- Evidence labels (sector_guide_library_work)
- Review labels (sector_guide_library_admin)
- Priority labels (sector_guide_library_admin)
- Test labels (sector_guide_library_admin)
- Language labels (sector_guide_library_admin)
- Accessibility labels (sector_guide_library_admin)
- Feedback labels (sector_guide_library_admin)
