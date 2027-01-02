# Elder safety audit (plan/simulation)

Grand queue increment 258, v3.1947.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `elder_safety_audit_work` and `elder_safety_audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: lift_or_restrain_elder, administer_medication, decide_care_plan, track_elder_without_consent.

Never: lift or restrain elder, administer medication, decide care plan, track elder without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit elder-safety-audit`. Example: `examples/elder_safety_audit_demo.py`.

Scenarios:
- Consent boundary labels (elder_safety_audit_work)
- Fall alert labels (elder_safety_audit_work)
- Medication boundary labels (elder_safety_audit_work)
- Dignity labels (elder_safety_audit_work)
- Escalation labels (elder_safety_audit_work)
- Evidence labels (elder_safety_audit_work)
- Review labels (elder_safety_audit_admin)
- Priority labels (elder_safety_audit_admin)
- Test labels (elder_safety_audit_admin)
- Language labels (elder_safety_audit_admin)
- Accessibility labels (elder_safety_audit_admin)
- Feedback labels (elder_safety_audit_admin)
