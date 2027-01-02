# Horse riding school depth (plan/simulation)

Grand queue increment 429, v3.2118.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `horse_riding_school_depth_work` and `horse_riding_school_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_horse_riding_school_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real horse riding school system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle horses, teach riding or treat injuries.

CLI: `automation-toolkit horse-riding-school-depth`. Example: `examples/horse_riding_school_depth_demo.py`.

Scenarios:
- Horse riding school Intake Labels (horse_riding_school_depth_work)
- Horse riding school Wayfinding Labels (horse_riding_school_depth_work)
- Horse riding school Queue Labels (horse_riding_school_depth_work)
- Horse riding school Stock Labels (horse_riding_school_depth_work)
- Horse riding school Accessibility Labels (horse_riding_school_depth_work)
- Horse riding school Activity Labels (horse_riding_school_depth_work)
- Horse riding school Maintenance Labels (horse_riding_school_depth_admin)
- Horse riding school Lost Property Labels (horse_riding_school_depth_admin)
- Horse riding school Incident Labels (horse_riding_school_depth_admin)
- Horse riding school Event Labels (horse_riding_school_depth_admin)
- Horse riding school Volunteer Labels (horse_riding_school_depth_admin)
- Horse riding school Handover Labels (horse_riding_school_depth_admin)
