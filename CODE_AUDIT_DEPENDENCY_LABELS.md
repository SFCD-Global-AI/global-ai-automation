# Code audit dependency labels (plan/simulation)

Grand queue increment 194, v3.1883.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `dependency_audit` and `audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: install_unreviewed_dependency, remove_dependency_without_test, auto_publish_audit, claim_security_certification.

Never: install unreviewed dependency, remove dependency without test, auto publish audit, claim security certification, buy/sell/pay/send/delete.

CLI: `automation-toolkit code-audit-dependency-labels`. Example: `examples/code_audit_dependency_labels_demo.py`.

Scenarios:
- Inventory Labels (dependency_audit)
- Duplicate Labels (dependency_audit)
- Naming Labels (dependency_audit)
- Coverage Labels (dependency_audit)
- Gap Labels (dependency_audit)
- Evidence Labels (dependency_audit)
- Review Labels (audit_admin)
- Priority Labels (audit_admin)
- Test Labels (audit_admin)
- Language Labels (audit_admin)
- Accessibility Labels (audit_admin)
- Feedback Labels (audit_admin)
