# Sailing school depth (plan/simulation)

Grand queue increment 426, v3.2115.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sailing_school_depth_work` and `sailing_school_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_sailing_school_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real sailing school system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never skipper boats, rescue people or certify sailors.

CLI: `automation-toolkit sailing-school-depth`. Example: `examples/sailing_school_depth_demo.py`.

Scenarios:
- Sailing school Intake Labels (sailing_school_depth_work)
- Sailing school Wayfinding Labels (sailing_school_depth_work)
- Sailing school Queue Labels (sailing_school_depth_work)
- Sailing school Stock Labels (sailing_school_depth_work)
- Sailing school Accessibility Labels (sailing_school_depth_work)
- Sailing school Activity Labels (sailing_school_depth_work)
- Sailing school Maintenance Labels (sailing_school_depth_admin)
- Sailing school Lost Property Labels (sailing_school_depth_admin)
- Sailing school Incident Labels (sailing_school_depth_admin)
- Sailing school Event Labels (sailing_school_depth_admin)
- Sailing school Volunteer Labels (sailing_school_depth_admin)
- Sailing school Handover Labels (sailing_school_depth_admin)
