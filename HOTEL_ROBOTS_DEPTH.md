# Hotel robots depth (plan/simulation)

Grand queue increment 320, v3.2009.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `hotel_robots_depth_work` and `hotel_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: enter_occupied_room_alone, collect_guest_data, decide_refund, repair_gas_or_electrical.

Never: enter occupied room alone, collect guest data, decide refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit hotel-robots-depth`. Example: `examples/hotel_robots_depth_demo.py`.

Scenarios:
- Guest Wayfinding labels (hotel_robots_depth_work)
- Luggage labels (hotel_robots_depth_work)
- Room Service Sealed labels (hotel_robots_depth_work)
- Housekeeping labels (hotel_robots_depth_work)
- Linen labels (hotel_robots_depth_work)
- Minibar Sealed labels (hotel_robots_depth_work)
- Maintenance labels (hotel_robots_depth_admin)
- Lost Property labels (hotel_robots_depth_admin)
- Accessible Request labels (hotel_robots_depth_admin)
- Event Room labels (hotel_robots_depth_admin)
- Incident labels (hotel_robots_depth_admin)
- Handover labels (hotel_robots_depth_admin)
