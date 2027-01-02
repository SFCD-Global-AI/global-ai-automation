# Memorial care depth (plan/simulation)

Grand queue increment 352, v3.2041.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `memorial_care_depth_work` and `memorial_care_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_memorial_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real memorial system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit memorial-care-depth`. Example: `examples/memorial_care_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (memorial_care_depth_work)
- Memorial Wayfinding Labels (memorial_care_depth_work)
- Memorial Queue Labels (memorial_care_depth_work)
- Memorial Stock Labels (memorial_care_depth_work)
- Memorial Accessibility Labels (memorial_care_depth_work)
- Memorial Activity Labels (memorial_care_depth_work)
- Memorial Maintenance Labels (memorial_care_depth_admin)
- Memorial Lost Property Labels (memorial_care_depth_admin)
- Memorial Incident Labels (memorial_care_depth_admin)
- Memorial Event Labels (memorial_care_depth_admin)
- Memorial Volunteer Labels (memorial_care_depth_admin)
- Memorial Handover Labels (memorial_care_depth_admin)
