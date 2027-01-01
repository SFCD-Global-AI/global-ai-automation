# Dance schools (plan/simulation)

Grand queue increment 157, v3.1846.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `school_activity` and `school_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: prescribe_training_or_treatment, supervise_minors_alone, grade_student, publish_recording_without_consent.

Never: prescribe training or treatment, supervise minors alone, grade student, publish recording without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit dance-schools`. Example: `examples/dance_schools_demo.py`.

Scenarios:
- Lesson Labels (school_activity)
- Warm Up Labels (school_activity)
- Rehearsal Labels (school_activity)
- Recital Labels (school_activity)
- Costume Labels (school_activity)
- Accessibility Labels (school_activity)
- Enrollment Labels (school_admin)
- Guardian Consent Labels (school_admin)
- Room Labels (school_admin)
- Teacher Labels (school_admin)
- Budget Draft Labels (school_admin)
- Feedback Labels (school_admin)
