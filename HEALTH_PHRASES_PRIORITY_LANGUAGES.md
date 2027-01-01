# Health phrases priority languages (plan/simulation)

Grand queue increment 190, v3.1879.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `health_phrases` and `phrase_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: diagnose_or_prescribe, claim_native_reviewed_without_review, auto_publish_pack, publish_personal_data.

Never: diagnose or prescribe, claim native reviewed without review, auto publish pack, publish personal data, buy/sell/pay/send/delete.

CLI: `automation-toolkit health-phrases-priority-languages`. Example: `examples/health_phrases_priority_languages_demo.py`.

Scenarios:
- Greeting Labels (health_phrases)
- Emergency Labels (health_phrases)
- Health Labels (health_phrases)
- School Labels (health_phrases)
- Transport Labels (health_phrases)
- Market Labels (health_phrases)
- Review Packet Labels (phrase_admin)
- Dialect Labels (phrase_admin)
- Pronunciation Labels (phrase_admin)
- Consent Labels (phrase_admin)
- Privacy Labels (phrase_admin)
- Feedback Labels (phrase_admin)
