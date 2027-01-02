# Warehouse robots depth (plan/simulation)

Grand queue increment 302, v3.1991.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `warehouse_robots_depth_work` and `warehouse_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: operate_forklift, open_parcels, command_real_robot, lift_heavy_load_alone.

Never: operate forklift, open parcels, command real robot, lift heavy load alone, buy/sell/pay/send/delete.

CLI: `automation-toolkit warehouse-robots-depth`. Example: `examples/warehouse_robots_depth_demo.py`.

Scenarios:
- Receiving labels (warehouse_robots_depth_work)
- Shelf labels (warehouse_robots_depth_work)
- Picking labels (warehouse_robots_depth_work)
- Packing labels (warehouse_robots_depth_work)
- Return labels (warehouse_robots_depth_work)
- Cold Chain labels (warehouse_robots_depth_work)
- Forklift Zone labels (warehouse_robots_depth_admin)
- Charging labels (warehouse_robots_depth_admin)
- Incident labels (warehouse_robots_depth_admin)
- Maintenance labels (warehouse_robots_depth_admin)
- Inventory labels (warehouse_robots_depth_admin)
- Handover labels (warehouse_robots_depth_admin)
