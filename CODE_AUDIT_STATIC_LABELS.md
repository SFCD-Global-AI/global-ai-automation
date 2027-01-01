# Code audit static labels (plan/simulation)

Grand queue increment 193, v3.1882.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `code_audit` and `audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: execute_unreviewed_code, delete_code_without_review, auto_publish_audit, claim_security_certification.

Never: execute unreviewed code, delete code without review, auto publish audit, claim security certification, buy/sell/pay/send/delete.

CLI: `automation-toolkit code-audit-static-labels`. Example: `examples/code_audit_static_labels_demo.py`.

Scenarios:
- Inventory Labels (code_audit)
- Duplicate Labels (code_audit)
- Naming Labels (code_audit)
- Coverage Labels (code_audit)
- Gap Labels (code_audit)
- Evidence Labels (code_audit)
- Review Labels (audit_admin)
- Priority Labels (audit_admin)
- Test Labels (audit_admin)
- Language Labels (audit_admin)
- Accessibility Labels (audit_admin)
- Feedback Labels (audit_admin)
