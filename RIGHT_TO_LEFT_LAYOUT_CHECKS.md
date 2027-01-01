# Right-to-left layout checks (plan/simulation)

Grand queue increment 238, v3.1927.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `right_to_left_layout_checks_work` and `right_to_left_layout_checks_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, publish_without_consent, use_phrases_for_medical_or_legal_decision, record_speakers_without_consent.

Never: claim native reviewed without documented review, publish without consent, use phrases for medical or legal decisions, record speakers without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit right-to-left-layout-checks`. Example: `examples/right_to_left_layout_checks_demo.py`.

Scenarios:
- Inventory Labels (right_to_left_layout_checks_work)
- Duplicate Labels (right_to_left_layout_checks_work)
- Naming Labels (right_to_left_layout_checks_work)
- Coverage Labels (right_to_left_layout_checks_work)
- Gap Labels (right_to_left_layout_checks_work)
- Evidence Labels (right_to_left_layout_checks_work)
- Review Labels (right_to_left_layout_checks_admin)
- Priority Labels (right_to_left_layout_checks_admin)
- Test Labels (right_to_left_layout_checks_admin)
- Language Labels (right_to_left_layout_checks_admin)
- Accessibility Labels (right_to_left_layout_checks_admin)
- Feedback Labels (right_to_left_layout_checks_admin)
