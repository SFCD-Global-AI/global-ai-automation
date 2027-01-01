# Dialect notes collection (plan/simulation)

Grand queue increment 236, v3.1925.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `dialect_notes_collection_work` and `dialect_notes_collection_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, publish_without_consent, use_phrases_for_medical_or_legal_decision, record_speakers_without_consent.

Never: claim native reviewed without documented review, publish without consent, use phrases for medical or legal decisions, record speakers without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit dialect-notes-collection`. Example: `examples/dialect_notes_collection_demo.py`.

Scenarios:
- Inventory Labels (dialect_notes_collection_work)
- Duplicate Labels (dialect_notes_collection_work)
- Naming Labels (dialect_notes_collection_work)
- Coverage Labels (dialect_notes_collection_work)
- Gap Labels (dialect_notes_collection_work)
- Evidence Labels (dialect_notes_collection_work)
- Review Labels (dialect_notes_collection_admin)
- Priority Labels (dialect_notes_collection_admin)
- Test Labels (dialect_notes_collection_admin)
- Language Labels (dialect_notes_collection_admin)
- Accessibility Labels (dialect_notes_collection_admin)
- Feedback Labels (dialect_notes_collection_admin)
