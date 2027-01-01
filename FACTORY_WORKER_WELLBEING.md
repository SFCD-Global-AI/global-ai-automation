# Factory worker wellbeing (plan/simulation)

Grand queue increment 235, v3.1924.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `factory_worker_wellbeing_work` and `factory_worker_wellbeing_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: drive_vehicle_or_boat_with_people, decide_route_safety_or_eligibility, enter_hazardous_area, track_or_record_people.

Never: drive vehicle or boat with people, decide route safety or eligibility, enter hazardous area, track or record people, buy/sell/pay/send/delete.

CLI: `automation-toolkit factory-worker-wellbeing`. Example: `examples/factory_worker_wellbeing_demo.py`.

Scenarios:
- Inventory Labels (factory_worker_wellbeing_work)
- Duplicate Labels (factory_worker_wellbeing_work)
- Naming Labels (factory_worker_wellbeing_work)
- Coverage Labels (factory_worker_wellbeing_work)
- Gap Labels (factory_worker_wellbeing_work)
- Evidence Labels (factory_worker_wellbeing_work)
- Review Labels (factory_worker_wellbeing_admin)
- Priority Labels (factory_worker_wellbeing_admin)
- Test Labels (factory_worker_wellbeing_admin)
- Language Labels (factory_worker_wellbeing_admin)
- Accessibility Labels (factory_worker_wellbeing_admin)
- Feedback Labels (factory_worker_wellbeing_admin)
