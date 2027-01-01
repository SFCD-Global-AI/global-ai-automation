# Coastal communities (plan/simulation)

Grand queue increment 230, v3.1919.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `coastal_communities_work` and `coastal_communities_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: drive_vehicle_or_boat_with_people, decide_route_safety_or_eligibility, enter_hazardous_area, track_or_record_people.

Never: drive vehicle or boat with people, decide route safety or eligibility, enter hazardous area, track or record people, buy/sell/pay/send/delete.

CLI: `automation-toolkit coastal-communities`. Example: `examples/coastal_communities_demo.py`.

Scenarios:
- Inventory Labels (coastal_communities_work)
- Duplicate Labels (coastal_communities_work)
- Naming Labels (coastal_communities_work)
- Coverage Labels (coastal_communities_work)
- Gap Labels (coastal_communities_work)
- Evidence Labels (coastal_communities_work)
- Review Labels (coastal_communities_admin)
- Priority Labels (coastal_communities_admin)
- Test Labels (coastal_communities_admin)
- Language Labels (coastal_communities_admin)
- Accessibility Labels (coastal_communities_admin)
- Feedback Labels (coastal_communities_admin)
