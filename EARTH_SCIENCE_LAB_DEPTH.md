# Earth science lab depth (plan/simulation)

Grand queue increment 407, v3.2096.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `earth_science_lab_depth_work` and `earth_science_lab_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_earth_science_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real earth science lab system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle hazardous samples, certify results or dispose waste.

CLI: `automation-toolkit earth-science-lab-depth`. Example: `examples/earth_science_lab_depth_demo.py`.

Scenarios:
- Earth science lab Intake Labels (earth_science_lab_depth_work)
- Earth science lab Wayfinding Labels (earth_science_lab_depth_work)
- Earth science lab Queue Labels (earth_science_lab_depth_work)
- Earth science lab Stock Labels (earth_science_lab_depth_work)
- Earth science lab Accessibility Labels (earth_science_lab_depth_work)
- Earth science lab Activity Labels (earth_science_lab_depth_work)
- Earth science lab Maintenance Labels (earth_science_lab_depth_admin)
- Earth science lab Lost Property Labels (earth_science_lab_depth_admin)
- Earth science lab Incident Labels (earth_science_lab_depth_admin)
- Earth science lab Event Labels (earth_science_lab_depth_admin)
- Earth science lab Volunteer Labels (earth_science_lab_depth_admin)
- Earth science lab Handover Labels (earth_science_lab_depth_admin)
