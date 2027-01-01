# Delivery rider safety (plan/simulation)

Grand queue increment 129, v3.1818.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `rider_safety` and `rider_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: ride_through_flood, speed_to_meet_deadline, ignore_injury_report, certify_vehicle_brakes.

Never: ride through flood, speed to meet deadline, ignore injury report, certify vehicle brakes, buy/sell/pay/send/delete.

CLI: `automation-toolkit delivery-rider-safety`. Example: `examples/delivery_rider_safety_demo.py`.

Scenarios:
- Helmet Check Labels (rider_safety)
- Visibility Labels (rider_safety)
- Rest Break Labels (rider_safety)
- Weather Stop Labels (rider_safety)
- Load Balance Labels (rider_safety)
- Route Hazard Labels (rider_safety)
- Incident Labels (rider_admin)
- Training Labels (rider_admin)
- Equipment Labels (rider_admin)
- Schedule Labels (rider_admin)
- Support Contact Labels (rider_admin)
- Feedback Labels (rider_admin)
