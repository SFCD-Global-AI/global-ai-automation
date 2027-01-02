# Vehicle boundary audit (plan/simulation)

Grand queue increment 260, v3.1949.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `vehicle_boundary_audit_work` and `vehicle_boundary_audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: drive_real_vehicle, repair_brakes_or_steering, decide_route_safety, disable_vehicle_safety.

Never: drive real vehicle, repair brakes or steering, decide route safety, disable vehicle safety, buy/sell/pay/send/delete.

CLI: `automation-toolkit vehicle-boundary-audit`. Example: `examples/vehicle_boundary_audit_demo.py`.

Scenarios:
- Driving boundary labels (vehicle_boundary_audit_work)
- Maintenance boundary labels (vehicle_boundary_audit_work)
- Route boundary labels (vehicle_boundary_audit_work)
- Passenger labels (vehicle_boundary_audit_work)
- Escalation labels (vehicle_boundary_audit_work)
- Evidence labels (vehicle_boundary_audit_work)
- Review labels (vehicle_boundary_audit_admin)
- Priority labels (vehicle_boundary_audit_admin)
- Test labels (vehicle_boundary_audit_admin)
- Language labels (vehicle_boundary_audit_admin)
- Accessibility labels (vehicle_boundary_audit_admin)
- Feedback labels (vehicle_boundary_audit_admin)
