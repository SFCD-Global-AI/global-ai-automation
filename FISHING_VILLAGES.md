# Fishing villages (plan/simulation)

Grand queue increment 233, v3.1922.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `fishing_villages_work` and `fishing_villages_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: drive_vehicle_or_boat_with_people, decide_route_safety_or_eligibility, enter_hazardous_area, track_or_record_people.

Never: drive vehicle or boat with people, decide route safety or eligibility, enter hazardous area, track or record people, buy/sell/pay/send/delete.

CLI: `automation-toolkit fishing-villages`. Example: `examples/fishing_villages_demo.py`.

Scenarios:
- Inventory Labels (fishing_villages_work)
- Duplicate Labels (fishing_villages_work)
- Naming Labels (fishing_villages_work)
- Coverage Labels (fishing_villages_work)
- Gap Labels (fishing_villages_work)
- Evidence Labels (fishing_villages_work)
- Review Labels (fishing_villages_admin)
- Priority Labels (fishing_villages_admin)
- Test Labels (fishing_villages_admin)
- Language Labels (fishing_villages_admin)
- Accessibility Labels (fishing_villages_admin)
- Feedback Labels (fishing_villages_admin)
