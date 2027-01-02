# Metro transit shadow (plan/simulation)

Grand queue increment 326, v3.2015.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `metro_transit_shadow_work` and `metro_transit_shadow_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_metro_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real metro system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit metro-transit-shadow`. Example: `examples/metro_transit_shadow_demo.py`.

Scenarios:
- Metro Intake Labels (metro_transit_shadow_work)
- Metro Wayfinding Labels (metro_transit_shadow_work)
- Metro Queue Labels (metro_transit_shadow_work)
- Metro Stock Labels (metro_transit_shadow_work)
- Metro Accessibility Labels (metro_transit_shadow_work)
- Metro Activity Labels (metro_transit_shadow_work)
- Metro Maintenance Labels (metro_transit_shadow_admin)
- Metro Lost Property Labels (metro_transit_shadow_admin)
- Metro Incident Labels (metro_transit_shadow_admin)
- Metro Event Labels (metro_transit_shadow_admin)
- Metro Volunteer Labels (metro_transit_shadow_admin)
- Metro Handover Labels (metro_transit_shadow_admin)
