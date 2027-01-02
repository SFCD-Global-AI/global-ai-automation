# Manufacturer adapter checklist (plan/simulation)

Grand queue increment 293, v3.1982.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `manufacturer_adapter_checklist_work` and `manufacturer_adapter_checklist_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_robot, bypass_certified_layer, remove_emergency_stop, certify_adapter.

Never: command real robot, bypass certified layer, remove emergency stop, certify adapter, buy/sell/pay/send/delete.

CLI: `automation-toolkit manufacturer-adapter-checklist`. Example: `examples/manufacturer_adapter_checklist_demo.py`.

Scenarios:
- Adapter Inventory labels (manufacturer_adapter_checklist_work)
- Interface labels (manufacturer_adapter_checklist_work)
- Permission labels (manufacturer_adapter_checklist_work)
- Shadow Mode labels (manufacturer_adapter_checklist_work)
- Emergency Stop Declared labels (manufacturer_adapter_checklist_work)
- Sensor labels (manufacturer_adapter_checklist_work)
- Log labels (manufacturer_adapter_checklist_admin)
- Version labels (manufacturer_adapter_checklist_admin)
- Test Evidence labels (manufacturer_adapter_checklist_admin)
- Handover labels (manufacturer_adapter_checklist_admin)
- Support labels (manufacturer_adapter_checklist_admin)
- Rollback labels (manufacturer_adapter_checklist_admin)
