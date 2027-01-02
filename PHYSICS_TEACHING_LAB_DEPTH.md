# Physics teaching lab depth (plan/simulation)

Grand queue increment 405, v3.2094.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `physics_teaching_lab_depth_work` and `physics_teaching_lab_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_physics_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real physics teaching lab system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never use high voltage or lasers or supervise experiments alone.

CLI: `automation-toolkit physics-teaching-lab-depth`. Example: `examples/physics_teaching_lab_depth_demo.py`.

Scenarios:
- Physics teaching lab Intake Labels (physics_teaching_lab_depth_work)
- Physics teaching lab Wayfinding Labels (physics_teaching_lab_depth_work)
- Physics teaching lab Queue Labels (physics_teaching_lab_depth_work)
- Physics teaching lab Stock Labels (physics_teaching_lab_depth_work)
- Physics teaching lab Accessibility Labels (physics_teaching_lab_depth_work)
- Physics teaching lab Activity Labels (physics_teaching_lab_depth_work)
- Physics teaching lab Maintenance Labels (physics_teaching_lab_depth_admin)
- Physics teaching lab Lost Property Labels (physics_teaching_lab_depth_admin)
- Physics teaching lab Incident Labels (physics_teaching_lab_depth_admin)
- Physics teaching lab Event Labels (physics_teaching_lab_depth_admin)
- Physics teaching lab Volunteer Labels (physics_teaching_lab_depth_admin)
- Physics teaching lab Handover Labels (physics_teaching_lab_depth_admin)
