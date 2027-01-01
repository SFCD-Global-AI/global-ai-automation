# Demo filter accessibility labels (plan/simulation)

Grand queue increment 198, v3.1887.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `demo_accessibility` and `demo_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: track_visitor_without_consent, remove_accessibility_labels, auto_publish_demo, claim_native_reviewed_without_review.

Never: track visitor without consent, remove accessibility labels, auto publish demo, claim native reviewed without review, buy/sell/pay/send/delete.

CLI: `automation-toolkit demo-filter-accessibility-labels`. Example: `examples/demo_filter_accessibility_labels_demo.py`.

Scenarios:
- Example Labels (demo_accessibility)
- Translation Labels (demo_accessibility)
- Glossary Labels (demo_accessibility)
- Pronunciation Labels (demo_accessibility)
- Accessibility Labels (demo_accessibility)
- Evidence Labels (demo_accessibility)
- Review Labels (demo_admin)
- Consent Labels (demo_admin)
- Privacy Labels (demo_admin)
- Version Labels (demo_admin)
- Feedback Labels (demo_admin)
- Archive Labels (demo_admin)
