# Recipe naming audit (plan/simulation)

Grand queue increment 182, v3.1871.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `naming_audit` and `audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: rename_without_migration_note, use_misleading_safety_name, auto_publish_audit, remove_safety_stop.

Never: rename without migration note, use misleading safety name, auto publish audit, remove safety stop, buy/sell/pay/send/delete.

CLI: `automation-toolkit recipe-naming-audit`. Example: `examples/recipe_naming_audit_demo.py`.

Scenarios:
- Inventory Labels (naming_audit)
- Duplicate Labels (naming_audit)
- Naming Labels (naming_audit)
- Coverage Labels (naming_audit)
- Gap Labels (naming_audit)
- Evidence Labels (naming_audit)
- Review Labels (audit_admin)
- Priority Labels (audit_admin)
- Test Labels (audit_admin)
- Language Labels (audit_admin)
- Accessibility Labels (audit_admin)
- Feedback Labels (audit_admin)
