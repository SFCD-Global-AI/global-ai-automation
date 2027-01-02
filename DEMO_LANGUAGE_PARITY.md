# Demo PT/EN/ES parity (plan/simulation)

Grand queue increment 275, v3.1964.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `demo_language_parity_work` and `demo_language_parity_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: collect_visitor_data, publish_without_review, claim_native_review, bypass_approval_stops.

Never: collect visitor data, publish without review, claim native review, bypass approval stops, buy/sell/pay/send/delete.

CLI: `automation-toolkit demo-language-parity`. Example: `examples/demo_language_parity_demo.py`.

Scenarios:
- String inventory labels (demo_language_parity_work)
- Parity labels (demo_language_parity_work)
- Glossary labels (demo_language_parity_work)
- Layout labels (demo_language_parity_work)
- Gap labels (demo_language_parity_work)
- Evidence labels (demo_language_parity_work)
- Review labels (demo_language_parity_admin)
- Priority labels (demo_language_parity_admin)
- Test labels (demo_language_parity_admin)
- Language labels (demo_language_parity_admin)
- Accessibility labels (demo_language_parity_admin)
- Feedback labels (demo_language_parity_admin)
