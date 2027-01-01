# Art schools (plan/simulation)

Grand queue increment 156, v3.1845.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `school_activity` and `school_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: grade_student, supervise_minors_alone, sell_student_work_without_consent, handle_hazardous_solvents_unsupervised.

Never: grade student, supervise minors alone, sell student work without consent, handle hazardous solvents unsupervised, buy/sell/pay/send/delete.

CLI: `automation-toolkit art-schools`. Example: `examples/art_schools_demo.py`.

Scenarios:
- Lesson Labels (school_activity)
- Materials Labels (school_activity)
- Exhibition Labels (school_activity)
- Portfolio Labels (school_activity)
- Safety Labels (school_activity)
- Accessibility Labels (school_activity)
- Enrollment Labels (school_admin)
- Guardian Consent Labels (school_admin)
- Room Labels (school_admin)
- Teacher Labels (school_admin)
- Budget Draft Labels (school_admin)
- Feedback Labels (school_admin)
