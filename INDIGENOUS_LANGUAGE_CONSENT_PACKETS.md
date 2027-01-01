# Indigenous language consent packets (plan/simulation)

Grand queue increment 241, v3.1930.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `indigenous_language_consent_packets_work` and `indigenous_language_consent_packets_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, publish_without_consent, use_phrases_for_medical_or_legal_decision, record_speakers_without_consent.

Never: claim native reviewed without documented review, publish without consent, use phrases for medical or legal decisions, record speakers without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit indigenous-language-consent-packets`. Example: `examples/indigenous_language_consent_packets_demo.py`.

Scenarios:
- Inventory Labels (indigenous_language_consent_packets_work)
- Duplicate Labels (indigenous_language_consent_packets_work)
- Naming Labels (indigenous_language_consent_packets_work)
- Coverage Labels (indigenous_language_consent_packets_work)
- Gap Labels (indigenous_language_consent_packets_work)
- Evidence Labels (indigenous_language_consent_packets_work)
- Review Labels (indigenous_language_consent_packets_admin)
- Priority Labels (indigenous_language_consent_packets_admin)
- Test Labels (indigenous_language_consent_packets_admin)
- Language Labels (indigenous_language_consent_packets_admin)
- Accessibility Labels (indigenous_language_consent_packets_admin)
- Feedback Labels (indigenous_language_consent_packets_admin)
