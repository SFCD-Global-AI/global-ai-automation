# Emergency boundary audit (plan/simulation)

Grand queue increment 262, v3.1951.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `emergency_boundary_audit_work` and `emergency_boundary_audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: perform_rescue, order_evacuation, treat_casualties, enter_hazard_zone.

Never: perform rescue, order evacuation, treat casualties, enter hazard zone, buy/sell/pay/send/delete.

CLI: `automation-toolkit emergency-boundary-audit`. Example: `examples/emergency_boundary_audit_demo.py`.

Scenarios:
- Rescue boundary labels (emergency_boundary_audit_work)
- Evacuation boundary labels (emergency_boundary_audit_work)
- Casualty boundary labels (emergency_boundary_audit_work)
- Hazard zone labels (emergency_boundary_audit_work)
- Escalation labels (emergency_boundary_audit_work)
- Evidence labels (emergency_boundary_audit_work)
- Review labels (emergency_boundary_audit_admin)
- Priority labels (emergency_boundary_audit_admin)
- Test labels (emergency_boundary_audit_admin)
- Language labels (emergency_boundary_audit_admin)
- Accessibility labels (emergency_boundary_audit_admin)
- Feedback labels (emergency_boundary_audit_admin)
