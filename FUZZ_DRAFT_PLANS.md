# Fuzz draft plans (plan/simulation)

Grand queue increment 267, v3.1956.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `fuzz_draft_plans_work` and `fuzz_draft_plans_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: attack_real_system, bypass_approval_stops, publish_credentials_or_personal_data, auto_fix_production.

Never: attack real system, bypass approval stops, publish credentials or personal data, auto fix production, buy/sell/pay/send/delete.

CLI: `automation-toolkit fuzz-draft-plans`. Example: `examples/fuzz_draft_plans_demo.py`.

Scenarios:
- Draft inventory labels (fuzz_draft_plans_work)
- Quantity labels (fuzz_draft_plans_work)
- Duplicate labels (fuzz_draft_plans_work)
- Destination labels (fuzz_draft_plans_work)
- Refusal labels (fuzz_draft_plans_work)
- Evidence labels (fuzz_draft_plans_work)
- Review labels (fuzz_draft_plans_admin)
- Priority labels (fuzz_draft_plans_admin)
- Test labels (fuzz_draft_plans_admin)
- Language labels (fuzz_draft_plans_admin)
- Accessibility labels (fuzz_draft_plans_admin)
- Feedback labels (fuzz_draft_plans_admin)
