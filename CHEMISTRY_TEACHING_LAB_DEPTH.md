# Chemistry teaching lab depth (plan/simulation)

Grand queue increment 404, v3.2093.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `chemistry_teaching_lab_depth_work` and `chemistry_teaching_lab_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_chemistry_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real chemistry teaching lab system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle chemicals, supervise experiments alone or dispose waste.

CLI: `automation-toolkit chemistry-teaching-lab-depth`. Example: `examples/chemistry_teaching_lab_depth_demo.py`.

Scenarios:
- Chemistry teaching lab Intake Labels (chemistry_teaching_lab_depth_work)
- Chemistry teaching lab Wayfinding Labels (chemistry_teaching_lab_depth_work)
- Chemistry teaching lab Queue Labels (chemistry_teaching_lab_depth_work)
- Chemistry teaching lab Stock Labels (chemistry_teaching_lab_depth_work)
- Chemistry teaching lab Accessibility Labels (chemistry_teaching_lab_depth_work)
- Chemistry teaching lab Activity Labels (chemistry_teaching_lab_depth_work)
- Chemistry teaching lab Maintenance Labels (chemistry_teaching_lab_depth_admin)
- Chemistry teaching lab Lost Property Labels (chemistry_teaching_lab_depth_admin)
- Chemistry teaching lab Incident Labels (chemistry_teaching_lab_depth_admin)
- Chemistry teaching lab Event Labels (chemistry_teaching_lab_depth_admin)
- Chemistry teaching lab Volunteer Labels (chemistry_teaching_lab_depth_admin)
- Chemistry teaching lab Handover Labels (chemistry_teaching_lab_depth_admin)
