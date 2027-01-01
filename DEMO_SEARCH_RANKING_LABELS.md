# Demo search ranking labels (plan/simulation)

Grand queue increment 218, v3.1907.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `search_ranking` and `demo_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: track_visitor_without_consent, hide_safety_limits_in_demo, auto_publish_demo, sell_ranking_placement.

Never: track visitor without consent, hide safety limits in demo, auto publish demo, sell ranking placement, buy/sell/pay/send/delete.

CLI: `automation-toolkit demo-search-ranking-labels`. Example: `examples/demo_search_ranking_labels_demo.py`.

Scenarios:
- Example Labels (search_ranking)
- Translation Labels (search_ranking)
- Glossary Labels (search_ranking)
- Pronunciation Labels (search_ranking)
- Accessibility Labels (search_ranking)
- Evidence Labels (search_ranking)
- Review Labels (demo_admin)
- Consent Labels (demo_admin)
- Privacy Labels (demo_admin)
- Version Labels (demo_admin)
- Feedback Labels (demo_admin)
- Archive Labels (demo_admin)
