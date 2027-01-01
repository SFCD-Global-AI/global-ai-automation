# Recipe duplication audit (plan/simulation)

Grand queue increment 181, v3.1870.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `duplication_audit` and `audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: delete_duplicate_without_review, merge_recipes_without_review, auto_publish_audit, remove_safety_stop.

Never: delete duplicate without review, merge recipes without review, auto publish audit, remove safety stop, buy/sell/pay/send/delete.

CLI: `automation-toolkit recipe-duplication-audit`. Example: `examples/recipe_duplication_audit_demo.py`.

Scenarios:
- Inventory Labels (duplication_audit)
- Duplicate Labels (duplication_audit)
- Naming Labels (duplication_audit)
- Coverage Labels (duplication_audit)
- Gap Labels (duplication_audit)
- Evidence Labels (duplication_audit)
- Review Labels (audit_admin)
- Priority Labels (audit_admin)
- Test Labels (audit_admin)
- Language Labels (audit_admin)
- Accessibility Labels (audit_admin)
- Feedback Labels (audit_admin)
