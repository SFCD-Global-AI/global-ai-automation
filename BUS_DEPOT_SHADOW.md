# Bus depot shadow (plan/simulation)

Grand queue increment 327, v3.2016.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `bus_depot_shadow_work` and `bus_depot_shadow_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_bus_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real bus system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit bus-depot-shadow`. Example: `examples/bus_depot_shadow_demo.py`.

Scenarios:
- Bus Intake Labels (bus_depot_shadow_work)
- Bus Wayfinding Labels (bus_depot_shadow_work)
- Bus Queue Labels (bus_depot_shadow_work)
- Bus Stock Labels (bus_depot_shadow_work)
- Bus Accessibility Labels (bus_depot_shadow_work)
- Bus Activity Labels (bus_depot_shadow_work)
- Bus Maintenance Labels (bus_depot_shadow_admin)
- Bus Lost Property Labels (bus_depot_shadow_admin)
- Bus Incident Labels (bus_depot_shadow_admin)
- Bus Event Labels (bus_depot_shadow_admin)
- Bus Volunteer Labels (bus_depot_shadow_admin)
- Bus Handover Labels (bus_depot_shadow_admin)
