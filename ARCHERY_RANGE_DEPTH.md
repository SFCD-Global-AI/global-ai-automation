# Archery range depth (plan/simulation)

Grand queue increment 424, v3.2113.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `archery_range_depth_work` and `archery_range_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_archery_range_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real archery range system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle bows or arrows, supervise shooting or treat injuries.

CLI: `automation-toolkit archery-range-depth`. Example: `examples/archery_range_depth_demo.py`.

Scenarios:
- Archery range Intake Labels (archery_range_depth_work)
- Archery range Wayfinding Labels (archery_range_depth_work)
- Archery range Queue Labels (archery_range_depth_work)
- Archery range Stock Labels (archery_range_depth_work)
- Archery range Accessibility Labels (archery_range_depth_work)
- Archery range Activity Labels (archery_range_depth_work)
- Archery range Maintenance Labels (archery_range_depth_admin)
- Archery range Lost Property Labels (archery_range_depth_admin)
- Archery range Incident Labels (archery_range_depth_admin)
- Archery range Event Labels (archery_range_depth_admin)
- Archery range Volunteer Labels (archery_range_depth_admin)
- Archery range Handover Labels (archery_range_depth_admin)
