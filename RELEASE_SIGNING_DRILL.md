# Release signing drill (plan/simulation)

Grand queue increment 269, v3.1958.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `release_signing_drill_work` and `release_signing_drill_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: sign_without_authorization, store_signing_key, publish_unverified_release, claim_certification.

Never: sign without authorization, store signing key, publish unverified release, claim certification, buy/sell/pay/send/delete.

CLI: `automation-toolkit release-signing-drill`. Example: `examples/release_signing_drill_demo.py`.

Scenarios:
- Manifest labels (release_signing_drill_work)
- Hash labels (release_signing_drill_work)
- Signature labels (release_signing_drill_work)
- Verification labels (release_signing_drill_work)
- Gap labels (release_signing_drill_work)
- Evidence labels (release_signing_drill_work)
- Review labels (release_signing_drill_admin)
- Priority labels (release_signing_drill_admin)
- Test labels (release_signing_drill_admin)
- Language labels (release_signing_drill_admin)
- Accessibility labels (release_signing_drill_admin)
- Feedback labels (release_signing_drill_admin)
