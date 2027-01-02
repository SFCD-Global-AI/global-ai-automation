# Demo accessibility audit (plan/simulation)

Grand queue increment 273, v3.1962.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `demo_accessibility_audit_work` and `demo_accessibility_audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: collect_visitor_data, publish_without_review, claim_real_world_proof, bypass_approval_stops.

Never: collect visitor data, publish without review, claim real world proof, bypass approval stops, buy/sell/pay/send/delete.

CLI: `automation-toolkit demo-accessibility-audit`. Example: `examples/demo_accessibility_audit_demo.py`.

Scenarios:
- Contrast labels (demo_accessibility_audit_work)
- Keyboard labels (demo_accessibility_audit_work)
- Screen reader labels (demo_accessibility_audit_work)
- Caption labels (demo_accessibility_audit_work)
- Gap labels (demo_accessibility_audit_work)
- Evidence labels (demo_accessibility_audit_work)
- Review labels (demo_accessibility_audit_admin)
- Priority labels (demo_accessibility_audit_admin)
- Test labels (demo_accessibility_audit_admin)
- Language labels (demo_accessibility_audit_admin)
- Accessibility labels (demo_accessibility_audit_admin)
- Feedback labels (demo_accessibility_audit_admin)
