# Surf school depth (plan/simulation)

Grand queue increment 427, v3.2116.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `surf_school_depth_work` and `surf_school_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_surf_school_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real surf school system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter surf, rescue people or certify instructors.

CLI: `automation-toolkit surf-school-depth`. Example: `examples/surf_school_depth_demo.py`.

Scenarios:
- Surf school Intake Labels (surf_school_depth_work)
- Surf school Wayfinding Labels (surf_school_depth_work)
- Surf school Queue Labels (surf_school_depth_work)
- Surf school Stock Labels (surf_school_depth_work)
- Surf school Accessibility Labels (surf_school_depth_work)
- Surf school Activity Labels (surf_school_depth_work)
- Surf school Maintenance Labels (surf_school_depth_admin)
- Surf school Lost Property Labels (surf_school_depth_admin)
- Surf school Incident Labels (surf_school_depth_admin)
- Surf school Event Labels (surf_school_depth_admin)
- Surf school Volunteer Labels (surf_school_depth_admin)
- Surf school Handover Labels (surf_school_depth_admin)
