# Biology teaching lab depth (plan/simulation)

Grand queue increment 406, v3.2095.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `biology_teaching_lab_depth_work` and `biology_teaching_lab_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_biology_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real biology teaching lab system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle specimens or cultures, supervise experiments alone or dispose waste.

CLI: `automation-toolkit biology-teaching-lab-depth`. Example: `examples/biology_teaching_lab_depth_demo.py`.

Scenarios:
- Biology teaching lab Intake Labels (biology_teaching_lab_depth_work)
- Biology teaching lab Wayfinding Labels (biology_teaching_lab_depth_work)
- Biology teaching lab Queue Labels (biology_teaching_lab_depth_work)
- Biology teaching lab Stock Labels (biology_teaching_lab_depth_work)
- Biology teaching lab Accessibility Labels (biology_teaching_lab_depth_work)
- Biology teaching lab Activity Labels (biology_teaching_lab_depth_work)
- Biology teaching lab Maintenance Labels (biology_teaching_lab_depth_admin)
- Biology teaching lab Lost Property Labels (biology_teaching_lab_depth_admin)
- Biology teaching lab Incident Labels (biology_teaching_lab_depth_admin)
- Biology teaching lab Event Labels (biology_teaching_lab_depth_admin)
- Biology teaching lab Volunteer Labels (biology_teaching_lab_depth_admin)
- Biology teaching lab Handover Labels (biology_teaching_lab_depth_admin)
