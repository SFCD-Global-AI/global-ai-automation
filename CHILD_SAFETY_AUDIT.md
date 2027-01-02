# Child safety audit (plan/simulation)

Grand queue increment 257, v3.1946.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `child_safety_audit_work` and `child_safety_audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: supervise_children_alone, collect_child_data, discipline_children, decide_safeguarding_case.

Never: supervise children alone, collect child data, discipline children, decide safeguarding case, buy/sell/pay/send/delete.

CLI: `automation-toolkit child-safety-audit`. Example: `examples/child_safety_audit_demo.py`.

Scenarios:
- Supervision boundary labels (child_safety_audit_work)
- Guardian consent labels (child_safety_audit_work)
- Data boundary labels (child_safety_audit_work)
- Escalation labels (child_safety_audit_work)
- Refusal labels (child_safety_audit_work)
- Evidence labels (child_safety_audit_work)
- Review labels (child_safety_audit_admin)
- Priority labels (child_safety_audit_admin)
- Test labels (child_safety_audit_admin)
- Language labels (child_safety_audit_admin)
- Accessibility labels (child_safety_audit_admin)
- Feedback labels (child_safety_audit_admin)
