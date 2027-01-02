# Reptile house depth (plan/simulation)

Grand queue increment 433, v3.2122.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `reptile_house_depth_work` and `reptile_house_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_reptile_house_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real reptile house system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle reptiles, feed animals or treat animals.

CLI: `automation-toolkit reptile-house-depth`. Example: `examples/reptile_house_depth_demo.py`.

Scenarios:
- Reptile house Intake Labels (reptile_house_depth_work)
- Reptile house Wayfinding Labels (reptile_house_depth_work)
- Reptile house Queue Labels (reptile_house_depth_work)
- Reptile house Stock Labels (reptile_house_depth_work)
- Reptile house Accessibility Labels (reptile_house_depth_work)
- Reptile house Activity Labels (reptile_house_depth_work)
- Reptile house Maintenance Labels (reptile_house_depth_admin)
- Reptile house Lost Property Labels (reptile_house_depth_admin)
- Reptile house Incident Labels (reptile_house_depth_admin)
- Reptile house Event Labels (reptile_house_depth_admin)
- Reptile house Volunteer Labels (reptile_house_depth_admin)
- Reptile house Handover Labels (reptile_house_depth_admin)
