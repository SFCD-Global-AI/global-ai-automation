# Medical boundary audit (plan/simulation)

Grand queue increment 259, v3.1948.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `medical_boundary_audit_work` and `medical_boundary_audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: diagnose_or_treat, prescribe_or_dose, operate_medical_device, triage_patients.

Never: diagnose or treat, prescribe or dose, operate medical device, triage patients, buy/sell/pay/send/delete.

CLI: `automation-toolkit medical-boundary-audit`. Example: `examples/medical_boundary_audit_demo.py`.

Scenarios:
- Logistics boundary labels (medical_boundary_audit_work)
- Diagnosis boundary labels (medical_boundary_audit_work)
- Medication boundary labels (medical_boundary_audit_work)
- Device boundary labels (medical_boundary_audit_work)
- Escalation labels (medical_boundary_audit_work)
- Evidence labels (medical_boundary_audit_work)
- Review labels (medical_boundary_audit_admin)
- Priority labels (medical_boundary_audit_admin)
- Test labels (medical_boundary_audit_admin)
- Language labels (medical_boundary_audit_admin)
- Accessibility labels (medical_boundary_audit_admin)
- Feedback labels (medical_boundary_audit_admin)
