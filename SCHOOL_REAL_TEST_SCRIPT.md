# School real-test script with evidence form (plan/simulation)

Grand queue increment 123, v3.1812.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `school_script` and `school_evidence` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: supervise_children_alone, grade_or_discipline, record_children_without_consent, collect_child_data.

Never: supervise children alone, grade/discipline, record children without consent, collect child data, buy/sell/pay/send/delete.

CLI: `automation-toolkit school-real-test-script`. Example: `examples/school_real_test_script_demo.py`.

Scenarios:
- Teacher Setup Labels (school_script)
- Classroom Task Labels (school_script)
- Reading Task Labels (school_script)
- Maths Task Labels (school_script)
- Language Task Labels (school_script)
- Accessibility Task Labels (school_script)
- Photo Evidence Labels (school_evidence)
- Video Evidence Labels (school_evidence)
- Timing Labels (school_evidence)
- Teacher Feedback Labels (school_evidence)
- Student Safety Labels (school_evidence)
- Return Form Labels (school_evidence)
