# Island logistics (plan/simulation)

Grand queue increment 226, v3.1915.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `island_logistics_work` and `island_logistics_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: drive_vehicle_or_boat_with_people, decide_route_safety_or_eligibility, enter_hazardous_area, track_or_record_people.

Never: drive vehicle or boat with people, decide route safety or eligibility, enter hazardous area, track or record people, buy/sell/pay/send/delete.

CLI: `automation-toolkit island-logistics`. Example: `examples/island_logistics_demo.py`.

Scenarios:
- Inventory Labels (island_logistics_work)
- Duplicate Labels (island_logistics_work)
- Naming Labels (island_logistics_work)
- Coverage Labels (island_logistics_work)
- Gap Labels (island_logistics_work)
- Evidence Labels (island_logistics_work)
- Review Labels (island_logistics_admin)
- Priority Labels (island_logistics_admin)
- Test Labels (island_logistics_admin)
- Language Labels (island_logistics_admin)
- Accessibility Labels (island_logistics_admin)
- Feedback Labels (island_logistics_admin)
