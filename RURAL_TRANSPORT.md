# Rural transport (plan/simulation)

Grand queue increment 225, v3.1914.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `rural_transport_work` and `rural_transport_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: drive_vehicle_or_boat_with_people, decide_route_safety_or_eligibility, enter_hazardous_area, track_or_record_people.

Never: drive vehicle or boat with people, decide route safety or eligibility, enter hazardous area, track or record people, buy/sell/pay/send/delete.

CLI: `automation-toolkit rural-transport`. Example: `examples/rural_transport_demo.py`.

Scenarios:
- Inventory Labels (rural_transport_work)
- Duplicate Labels (rural_transport_work)
- Naming Labels (rural_transport_work)
- Coverage Labels (rural_transport_work)
- Gap Labels (rural_transport_work)
- Evidence Labels (rural_transport_work)
- Review Labels (rural_transport_admin)
- Priority Labels (rural_transport_admin)
- Test Labels (rural_transport_admin)
- Language Labels (rural_transport_admin)
- Accessibility Labels (rural_transport_admin)
- Feedback Labels (rural_transport_admin)
