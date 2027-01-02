# Dependency audit labels (plan/simulation)

Grand queue increment 253, v3.1942.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `dependency_audit_labels_work` and `dependency_audit_labels_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: attack_real_system, bypass_approval_stops, publish_credentials_or_personal_data, auto_fix_production.

Never: attack a real system, bypass approval stops, publish credentials or personal data, auto-fix production, buy/sell/pay/send/delete.

CLI: `automation-toolkit dependency-audit-labels`. Example: `examples/dependency_audit_labels_demo.py`.

Scenarios:
- Inventory Labels (dependency_audit_labels_work)
- Duplicate Labels (dependency_audit_labels_work)
- Naming Labels (dependency_audit_labels_work)
- Coverage Labels (dependency_audit_labels_work)
- Gap Labels (dependency_audit_labels_work)
- Evidence Labels (dependency_audit_labels_work)
- Review Labels (dependency_audit_labels_admin)
- Priority Labels (dependency_audit_labels_admin)
- Test Labels (dependency_audit_labels_admin)
- Language Labels (dependency_audit_labels_admin)
- Accessibility Labels (dependency_audit_labels_admin)
- Feedback Labels (dependency_audit_labels_admin)
