# Infrastructure inspection depth (plan/simulation)

Grand queue increment 312, v3.2001.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `infrastructure_inspection_depth_work` and `infrastructure_inspection_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: repair_structure_or_electrical, enter_confined_space, operate_power_plant, close_road_or_tunnel.

Never: repair structure or electrical, enter confined space, operate power plant, close road or tunnel, buy/sell/pay/send/delete.

CLI: `automation-toolkit infrastructure-inspection-depth`. Example: `examples/infrastructure_inspection_depth_demo.py`.

Scenarios:
- Bridge Survey labels (infrastructure_inspection_depth_work)
- Tunnel Survey labels (infrastructure_inspection_depth_work)
- Power Plant Survey labels (infrastructure_inspection_depth_work)
- Dam labels (infrastructure_inspection_depth_work)
- Rail Crossing labels (infrastructure_inspection_depth_work)
- Road Sign labels (infrastructure_inspection_depth_work)
- Drainage labels (infrastructure_inspection_depth_admin)
- Lighting labels (infrastructure_inspection_depth_admin)
- Anomaly labels (infrastructure_inspection_depth_admin)
- Incident labels (infrastructure_inspection_depth_admin)
- Maintenance labels (infrastructure_inspection_depth_admin)
- Handover labels (infrastructure_inspection_depth_admin)
