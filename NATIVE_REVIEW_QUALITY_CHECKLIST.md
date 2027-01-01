# Native review quality checklist (plan/simulation)

Grand queue increment 243, v3.1932.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `native_review_quality_checklist_work` and `native_review_quality_checklist_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, publish_without_consent, use_phrases_for_medical_or_legal_decision, record_speakers_without_consent.

Never: claim native reviewed without documented review, publish without consent, use phrases for medical or legal decisions, record speakers without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit native-review-quality-checklist`. Example: `examples/native_review_quality_checklist_demo.py`.

Scenarios:
- Inventory Labels (native_review_quality_checklist_work)
- Duplicate Labels (native_review_quality_checklist_work)
- Naming Labels (native_review_quality_checklist_work)
- Coverage Labels (native_review_quality_checklist_work)
- Gap Labels (native_review_quality_checklist_work)
- Evidence Labels (native_review_quality_checklist_work)
- Review Labels (native_review_quality_checklist_admin)
- Priority Labels (native_review_quality_checklist_admin)
- Test Labels (native_review_quality_checklist_admin)
- Language Labels (native_review_quality_checklist_admin)
- Accessibility Labels (native_review_quality_checklist_admin)
- Feedback Labels (native_review_quality_checklist_admin)
