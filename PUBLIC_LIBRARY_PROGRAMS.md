# Public library programs (plan/simulation)

Grand queue increment 147, v3.1836.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `library_programs` and `library_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: censor_books, supervise_children_alone, track_reader_history, decide_membership_ban.

Never: censor books, supervise children alone, track reader history, decide membership ban, buy/sell/pay/send/delete.

CLI: `automation-toolkit public-library-programs`. Example: `examples/public_library_programs_demo.py`.

Scenarios:
- Reading Circle Labels (library_programs)
- Homework Labels (library_programs)
- Digital Help Labels (library_programs)
- Story Time Labels (library_programs)
- Language Labels (library_programs)
- Accessibility Labels (library_programs)
- Membership Labels (library_admin)
- Room Labels (library_admin)
- Materials Labels (library_admin)
- Volunteer Labels (library_admin)
- Privacy Labels (library_admin)
- Feedback Labels (library_admin)
