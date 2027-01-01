# Guides plain language labels (plan/simulation)

Grand queue increment 199, v3.1888.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `guide_labels` and `guide_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: publish_unreviewed_guide_claim, hide_safety_limits_in_guide, auto_publish_guide, claim_real_world_proof.

Never: publish unreviewed guide claim, hide safety limits in guide, auto publish guide, claim real world proof, buy/sell/pay/send/delete.

CLI: `automation-toolkit guides-plain-language-labels`. Example: `examples/guides_plain_language_labels_demo.py`.

Scenarios:
- Example Labels (guide_labels)
- Translation Labels (guide_labels)
- Glossary Labels (guide_labels)
- Pronunciation Labels (guide_labels)
- Accessibility Labels (guide_labels)
- Evidence Labels (guide_labels)
- Review Labels (guide_admin)
- Consent Labels (guide_admin)
- Privacy Labels (guide_admin)
- Version Labels (guide_admin)
- Feedback Labels (guide_admin)
- Archive Labels (guide_admin)
