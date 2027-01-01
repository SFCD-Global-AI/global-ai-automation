# School phrases priority languages (plan/simulation)

Grand queue increment 191, v3.1880.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `school_phrases` and `phrase_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: grade_or_discipline_student, collect_child_data, claim_native_reviewed_without_review, auto_publish_pack.

Never: grade or discipline student, collect child data, claim native reviewed without review, auto publish pack, buy/sell/pay/send/delete.

CLI: `automation-toolkit school-phrases-priority-languages`. Example: `examples/school_phrases_priority_languages_demo.py`.

Scenarios:
- Greeting Labels (school_phrases)
- Emergency Labels (school_phrases)
- Health Labels (school_phrases)
- School Labels (school_phrases)
- Transport Labels (school_phrases)
- Market Labels (school_phrases)
- Review Packet Labels (phrase_admin)
- Dialect Labels (phrase_admin)
- Pronunciation Labels (phrase_admin)
- Consent Labels (phrase_admin)
- Privacy Labels (phrase_admin)
- Feedback Labels (phrase_admin)
