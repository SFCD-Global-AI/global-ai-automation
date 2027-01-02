# Sports facility depth (plan/simulation)

Grand queue increment 369, v3.2058.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sports_facility_depth_work` and `sports_facility_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_sports_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real sports facility system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never prescribe training or medicine, certify equipment safety or collect member data.

CLI: `automation-toolkit sports-facility-depth`. Example: `examples/sports_facility_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (sports_facility_depth_work)
- Memorial Wayfinding Labels (sports_facility_depth_work)
- Memorial Queue Labels (sports_facility_depth_work)
- Memorial Stock Labels (sports_facility_depth_work)
- Memorial Accessibility Labels (sports_facility_depth_work)
- Memorial Activity Labels (sports_facility_depth_work)
- Memorial Maintenance Labels (sports_facility_depth_admin)
- Memorial Lost Property Labels (sports_facility_depth_admin)
- Memorial Incident Labels (sports_facility_depth_admin)
- Memorial Event Labels (sports_facility_depth_admin)
- Memorial Volunteer Labels (sports_facility_depth_admin)
- Memorial Handover Labels (sports_facility_depth_admin)
