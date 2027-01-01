# Language registry freshness audit (plan/simulation)

Grand queue increment 245, v3.1934.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `language_registry_freshness_audit_work` and `language_registry_freshness_audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, publish_without_consent, use_phrases_for_medical_or_legal_decision, record_speakers_without_consent.

Never: claim native reviewed without documented review, publish without consent, use phrases for medical or legal decisions, record speakers without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit language-registry-freshness-audit`. Example: `examples/language_registry_freshness_audit_demo.py`.

Scenarios:
- Inventory Labels (language_registry_freshness_audit_work)
- Duplicate Labels (language_registry_freshness_audit_work)
- Naming Labels (language_registry_freshness_audit_work)
- Coverage Labels (language_registry_freshness_audit_work)
- Gap Labels (language_registry_freshness_audit_work)
- Evidence Labels (language_registry_freshness_audit_work)
- Review Labels (language_registry_freshness_audit_admin)
- Priority Labels (language_registry_freshness_audit_admin)
- Test Labels (language_registry_freshness_audit_admin)
- Language Labels (language_registry_freshness_audit_admin)
- Accessibility Labels (language_registry_freshness_audit_admin)
- Feedback Labels (language_registry_freshness_audit_admin)
