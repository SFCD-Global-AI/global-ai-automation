# Manufacturer emergency-stop guide (plan/simulation)

Grand queue increment 295, v3.1984.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `manufacturer_emergency_stop_guide_work` and `manufacturer_emergency_stop_guide_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: remove_emergency_stop, reset_after_incident_alone, certify_safety, command_real_robot.

Never: remove emergency stop, reset after incident alone, certify safety, command real robot, buy/sell/pay/send/delete.

CLI: `automation-toolkit manufacturer-emergency-stop-guide`. Example: `examples/manufacturer_emergency_stop_guide_demo.py`.

Scenarios:
- Stop Inventory labels (manufacturer_emergency_stop_guide_work)
- Location labels (manufacturer_emergency_stop_guide_work)
- Test Schedule Declared labels (manufacturer_emergency_stop_guide_work)
- Access labels (manufacturer_emergency_stop_guide_work)
- Signage labels (manufacturer_emergency_stop_guide_work)
- Drill labels (manufacturer_emergency_stop_guide_work)
- Incident Note labels (manufacturer_emergency_stop_guide_admin)
- Reset Authority labels (manufacturer_emergency_stop_guide_admin)
- Maintenance labels (manufacturer_emergency_stop_guide_admin)
- Training labels (manufacturer_emergency_stop_guide_admin)
- Audit labels (manufacturer_emergency_stop_guide_admin)
- Rollback labels (manufacturer_emergency_stop_guide_admin)
