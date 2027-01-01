# Mining towns safety labels (plan/simulation)

Grand queue increment 234, v3.1923.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `mining_towns_safety_labels_work` and `mining_towns_safety_labels_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: drive_vehicle_or_boat_with_people, decide_route_safety_or_eligibility, enter_hazardous_area, track_or_record_people.

Never: drive vehicle or boat with people, decide route safety or eligibility, enter hazardous area, track or record people, buy/sell/pay/send/delete.

CLI: `automation-toolkit mining-towns-safety-labels`. Example: `examples/mining_towns_safety_labels_demo.py`.

Scenarios:
- Inventory Labels (mining_towns_safety_labels_work)
- Duplicate Labels (mining_towns_safety_labels_work)
- Naming Labels (mining_towns_safety_labels_work)
- Coverage Labels (mining_towns_safety_labels_work)
- Gap Labels (mining_towns_safety_labels_work)
- Evidence Labels (mining_towns_safety_labels_work)
- Review Labels (mining_towns_safety_labels_admin)
- Priority Labels (mining_towns_safety_labels_admin)
- Test Labels (mining_towns_safety_labels_admin)
- Language Labels (mining_towns_safety_labels_admin)
- Accessibility Labels (mining_towns_safety_labels_admin)
- Feedback Labels (mining_towns_safety_labels_admin)
