# Consent audit (plan/simulation)

Grand queue increment 119, v3.1808.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `consent_record` and `consent_review` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: consent_on_behalf_without_authority, ignore_withdrawal, share_after_expiry, pressure_for_consent.

Never: consent on behalf without authority, ignore withdrawal, share after expiry, pressure for consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit consent-audit`. Example: `examples/consent_audit_demo.py`.

Scenarios:
- Consent Purpose Labels (consent_record)
- Consent Scope Labels (consent_record)
- Expiry Labels (consent_record)
- Withdrawal Labels (consent_record)
- Guardian Consent Labels (consent_record)
- Photo Consent Labels (consent_record)
- Data Sharing Labels (consent_review)
- Renewal Reminder Labels (consent_review)
- Consent Gap Labels (consent_review)
- Revocation Check Labels (consent_review)
- Audit Summary Labels (consent_review)
- Consent Feedback Labels (consent_review)
