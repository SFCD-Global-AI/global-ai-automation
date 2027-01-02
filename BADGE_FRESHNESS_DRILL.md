# Badge freshness drill (plan/simulation)

Grand queue increment 270, v3.1959.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `badge_freshness_drill_work` and `badge_freshness_drill_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: publish_false_badge, claim_certification, auto_fix_production, bypass_approval_stops.

Never: publish false badge, claim certification, auto fix production, bypass approval stops, buy/sell/pay/send/delete.

CLI: `automation-toolkit badge-freshness-drill`. Example: `examples/badge_freshness_drill_demo.py`.

Scenarios:
- Badge inventory labels (badge_freshness_drill_work)
- Freshness labels (badge_freshness_drill_work)
- Link labels (badge_freshness_drill_work)
- Count labels (badge_freshness_drill_work)
- Gap labels (badge_freshness_drill_work)
- Evidence labels (badge_freshness_drill_work)
- Review labels (badge_freshness_drill_admin)
- Priority labels (badge_freshness_drill_admin)
- Test labels (badge_freshness_drill_admin)
- Language labels (badge_freshness_drill_admin)
- Accessibility labels (badge_freshness_drill_admin)
- Feedback labels (badge_freshness_drill_admin)
