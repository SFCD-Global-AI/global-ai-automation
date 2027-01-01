# Demo search filters (plan/simulation)

Grand queue increment 197, v3.1886.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `demo_search` and `demo_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: track_visitor_without_consent, hide_safety_limits_in_demo, auto_publish_demo, claim_real_world_proof.

Never: track visitor without consent, hide safety limits in demo, auto publish demo, claim real world proof, buy/sell/pay/send/delete.

CLI: `automation-toolkit demo-search-filters`. Example: `examples/demo_search_filters_demo.py`.

Scenarios:
- Example Labels (demo_search)
- Translation Labels (demo_search)
- Glossary Labels (demo_search)
- Pronunciation Labels (demo_search)
- Accessibility Labels (demo_search)
- Evidence Labels (demo_search)
- Review Labels (demo_admin)
- Consent Labels (demo_admin)
- Privacy Labels (demo_admin)
- Version Labels (demo_admin)
- Feedback Labels (demo_admin)
- Archive Labels (demo_admin)
