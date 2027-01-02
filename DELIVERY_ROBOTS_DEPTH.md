# Delivery robots depth (plan/simulation)

Grand queue increment 311, v3.2000.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `delivery_robots_depth_work` and `delivery_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: drive_public_road, fly_drone, open_parcels, enter_customer_home.

Never: drive on public road, fly drone, open parcels, enter customer home, buy/sell/pay/send/delete.

CLI: `automation-toolkit delivery-robots-depth`. Example: `examples/delivery_robots_depth_demo.py`.

Scenarios:
- Warehouse Picking labels (delivery_robots_depth_work)
- Return labels (delivery_robots_depth_work)
- Cold Chain labels (delivery_robots_depth_work)
- Parcel Locker labels (delivery_robots_depth_work)
- Sidewalk Delivery labels (delivery_robots_depth_work)
- Rural Drone labels (delivery_robots_depth_work)
- Grocery Doorstep labels (delivery_robots_depth_admin)
- Sealed Pharmacy labels (delivery_robots_depth_admin)
- Route labels (delivery_robots_depth_admin)
- Incident labels (delivery_robots_depth_admin)
- Maintenance labels (delivery_robots_depth_admin)
- Handover labels (delivery_robots_depth_admin)
