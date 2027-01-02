# Escape room venue depth (plan/simulation)

Grand queue increment 421, v3.2110.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `escape_room_venue_depth_work` and `escape_room_venue_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_escape_room_venue_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real escape room venue system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never lock people in, operate effects or decide refunds.

CLI: `automation-toolkit escape-room-venue-depth`. Example: `examples/escape_room_venue_depth_demo.py`.

Scenarios:
- Escape room venue Intake Labels (escape_room_venue_depth_work)
- Escape room venue Wayfinding Labels (escape_room_venue_depth_work)
- Escape room venue Queue Labels (escape_room_venue_depth_work)
- Escape room venue Stock Labels (escape_room_venue_depth_work)
- Escape room venue Accessibility Labels (escape_room_venue_depth_work)
- Escape room venue Activity Labels (escape_room_venue_depth_work)
- Escape room venue Maintenance Labels (escape_room_venue_depth_admin)
- Escape room venue Lost Property Labels (escape_room_venue_depth_admin)
- Escape room venue Incident Labels (escape_room_venue_depth_admin)
- Escape room venue Event Labels (escape_room_venue_depth_admin)
- Escape room venue Volunteer Labels (escape_room_venue_depth_admin)
- Escape room venue Handover Labels (escape_room_venue_depth_admin)
