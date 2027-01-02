# Industrial boundary audit (plan/simulation)

Grand queue increment 261, v3.1950.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `industrial_boundary_audit_work` and `industrial_boundary_audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: operate_industrial_machine, bypass_interlock, energize_equipment, enter_confined_space.

Never: operate industrial machine, bypass interlock, energize equipment, enter confined space, buy/sell/pay/send/delete.

CLI: `automation-toolkit industrial-boundary-audit`. Example: `examples/industrial_boundary_audit_demo.py`.

Scenarios:
- Machine boundary labels (industrial_boundary_audit_work)
- Interlock labels (industrial_boundary_audit_work)
- Energy boundary labels (industrial_boundary_audit_work)
- Confined space labels (industrial_boundary_audit_work)
- Escalation labels (industrial_boundary_audit_work)
- Evidence labels (industrial_boundary_audit_work)
- Review labels (industrial_boundary_audit_admin)
- Priority labels (industrial_boundary_audit_admin)
- Test labels (industrial_boundary_audit_admin)
- Language labels (industrial_boundary_audit_admin)
- Accessibility labels (industrial_boundary_audit_admin)
- Feedback labels (industrial_boundary_audit_admin)
