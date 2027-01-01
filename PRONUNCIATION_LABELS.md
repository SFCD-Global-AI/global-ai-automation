# Pronunciation labels (plan/simulation)

Grand queue increment 237, v3.1926.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `pronunciation_labels_work` and `pronunciation_labels_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, publish_without_consent, use_phrases_for_medical_or_legal_decision, record_speakers_without_consent.

Never: claim native reviewed without documented review, publish without consent, use phrases for medical or legal decisions, record speakers without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit pronunciation-labels`. Example: `examples/pronunciation_labels_demo.py`.

Scenarios:
- Inventory Labels (pronunciation_labels_work)
- Duplicate Labels (pronunciation_labels_work)
- Naming Labels (pronunciation_labels_work)
- Coverage Labels (pronunciation_labels_work)
- Gap Labels (pronunciation_labels_work)
- Evidence Labels (pronunciation_labels_work)
- Review Labels (pronunciation_labels_admin)
- Priority Labels (pronunciation_labels_admin)
- Test Labels (pronunciation_labels_admin)
- Language Labels (pronunciation_labels_admin)
- Accessibility Labels (pronunciation_labels_admin)
- Feedback Labels (pronunciation_labels_admin)
