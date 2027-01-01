# Low-resource language packets (plan/simulation)

Grand queue increment 240, v3.1929.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `low_resource_language_packets_work` and `low_resource_language_packets_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, publish_without_consent, use_phrases_for_medical_or_legal_decision, record_speakers_without_consent.

Never: claim native reviewed without documented review, publish without consent, use phrases for medical or legal decisions, record speakers without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit low-resource-language-packets`. Example: `examples/low_resource_language_packets_demo.py`.

Scenarios:
- Inventory Labels (low_resource_language_packets_work)
- Duplicate Labels (low_resource_language_packets_work)
- Naming Labels (low_resource_language_packets_work)
- Coverage Labels (low_resource_language_packets_work)
- Gap Labels (low_resource_language_packets_work)
- Evidence Labels (low_resource_language_packets_work)
- Review Labels (low_resource_language_packets_admin)
- Priority Labels (low_resource_language_packets_admin)
- Test Labels (low_resource_language_packets_admin)
- Language Labels (low_resource_language_packets_admin)
- Accessibility Labels (low_resource_language_packets_admin)
- Feedback Labels (low_resource_language_packets_admin)
