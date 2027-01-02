# Dive centre depth (plan/simulation)

Grand queue increment 428, v3.2117.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `dive_centre_depth_work` and `dive_centre_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_dive_centre_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real dive centre system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never lead dives, fill cylinders or treat diving injuries.

CLI: `automation-toolkit dive-centre-depth`. Example: `examples/dive_centre_depth_demo.py`.

Scenarios:
- Dive centre Intake Labels (dive_centre_depth_work)
- Dive centre Wayfinding Labels (dive_centre_depth_work)
- Dive centre Queue Labels (dive_centre_depth_work)
- Dive centre Stock Labels (dive_centre_depth_work)
- Dive centre Accessibility Labels (dive_centre_depth_work)
- Dive centre Activity Labels (dive_centre_depth_work)
- Dive centre Maintenance Labels (dive_centre_depth_admin)
- Dive centre Lost Property Labels (dive_centre_depth_admin)
- Dive centre Incident Labels (dive_centre_depth_admin)
- Dive centre Event Labels (dive_centre_depth_admin)
- Dive centre Volunteer Labels (dive_centre_depth_admin)
- Dive centre Handover Labels (dive_centre_depth_admin)
