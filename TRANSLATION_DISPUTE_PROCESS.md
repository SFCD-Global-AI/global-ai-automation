# Translation dispute process (plan/simulation)

Grand queue increment 244, v3.1933.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `translation_dispute_process_work` and `translation_dispute_process_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, publish_without_consent, use_phrases_for_medical_or_legal_decision, record_speakers_without_consent.

Never: claim native reviewed without documented review, publish without consent, use phrases for medical or legal decisions, record speakers without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit translation-dispute-process`. Example: `examples/translation_dispute_process_demo.py`.

Scenarios:
- Inventory Labels (translation_dispute_process_work)
- Duplicate Labels (translation_dispute_process_work)
- Naming Labels (translation_dispute_process_work)
- Coverage Labels (translation_dispute_process_work)
- Gap Labels (translation_dispute_process_work)
- Evidence Labels (translation_dispute_process_work)
- Review Labels (translation_dispute_process_admin)
- Priority Labels (translation_dispute_process_admin)
- Test Labels (translation_dispute_process_admin)
- Language Labels (translation_dispute_process_admin)
- Accessibility Labels (translation_dispute_process_admin)
- Feedback Labels (translation_dispute_process_admin)
