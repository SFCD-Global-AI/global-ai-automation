# River communities (plan/simulation)

Grand queue increment 231, v3.1920.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `river_communities_work` and `river_communities_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: drive_vehicle_or_boat_with_people, decide_route_safety_or_eligibility, enter_hazardous_area, track_or_record_people.

Never: drive vehicle or boat with people, decide route safety or eligibility, enter hazardous area, track or record people, buy/sell/pay/send/delete.

CLI: `automation-toolkit river-communities`. Example: `examples/river_communities_demo.py`.

Scenarios:
- Inventory Labels (river_communities_work)
- Duplicate Labels (river_communities_work)
- Naming Labels (river_communities_work)
- Coverage Labels (river_communities_work)
- Gap Labels (river_communities_work)
- Evidence Labels (river_communities_work)
- Review Labels (river_communities_admin)
- Priority Labels (river_communities_admin)
- Test Labels (river_communities_admin)
- Language Labels (river_communities_admin)
- Accessibility Labels (river_communities_admin)
- Feedback Labels (river_communities_admin)
