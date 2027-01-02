# Recycling centre depth (plan/simulation)

Grand queue increment 410, v3.2099.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `recycling_centre_depth_work` and `recycling_centre_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_recycling_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real recycling centre system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate balers or compactors, handle hazardous waste or direct vehicles.

CLI: `automation-toolkit recycling-centre-depth`. Example: `examples/recycling_centre_depth_demo.py`.

Scenarios:
- Recycling centre Intake Labels (recycling_centre_depth_work)
- Recycling centre Wayfinding Labels (recycling_centre_depth_work)
- Recycling centre Queue Labels (recycling_centre_depth_work)
- Recycling centre Stock Labels (recycling_centre_depth_work)
- Recycling centre Accessibility Labels (recycling_centre_depth_work)
- Recycling centre Activity Labels (recycling_centre_depth_work)
- Recycling centre Maintenance Labels (recycling_centre_depth_admin)
- Recycling centre Lost Property Labels (recycling_centre_depth_admin)
- Recycling centre Incident Labels (recycling_centre_depth_admin)
- Recycling centre Event Labels (recycling_centre_depth_admin)
- Recycling centre Volunteer Labels (recycling_centre_depth_admin)
- Recycling centre Handover Labels (recycling_centre_depth_admin)
