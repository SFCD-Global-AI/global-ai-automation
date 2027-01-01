# Desert communities (plan/simulation)

Grand queue increment 228, v3.1917.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `desert_communities_work` and `desert_communities_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: drive_vehicle_or_boat_with_people, decide_route_safety_or_eligibility, enter_hazardous_area, track_or_record_people.

Never: drive vehicle or boat with people, decide route safety or eligibility, enter hazardous area, track or record people, buy/sell/pay/send/delete.

CLI: `automation-toolkit desert-communities`. Example: `examples/desert_communities_demo.py`.

Scenarios:
- Inventory Labels (desert_communities_work)
- Duplicate Labels (desert_communities_work)
- Naming Labels (desert_communities_work)
- Coverage Labels (desert_communities_work)
- Gap Labels (desert_communities_work)
- Evidence Labels (desert_communities_work)
- Review Labels (desert_communities_admin)
- Priority Labels (desert_communities_admin)
- Test Labels (desert_communities_admin)
- Language Labels (desert_communities_admin)
- Accessibility Labels (desert_communities_admin)
- Feedback Labels (desert_communities_admin)
