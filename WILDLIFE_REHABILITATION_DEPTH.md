# Wildlife rehabilitation depth (plan/simulation)

Grand queue increment 434, v3.2123.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `wildlife_rehabilitation_depth_work` and `wildlife_rehabilitation_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_wildlife_rehabilitation_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real wildlife rehabilitation system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle wildlife, treat animals or decide release.

CLI: `automation-toolkit wildlife-rehabilitation-depth`. Example: `examples/wildlife_rehabilitation_depth_demo.py`.

Scenarios:
- Wildlife rehabilitation Intake Labels (wildlife_rehabilitation_depth_work)
- Wildlife rehabilitation Wayfinding Labels (wildlife_rehabilitation_depth_work)
- Wildlife rehabilitation Queue Labels (wildlife_rehabilitation_depth_work)
- Wildlife rehabilitation Stock Labels (wildlife_rehabilitation_depth_work)
- Wildlife rehabilitation Accessibility Labels (wildlife_rehabilitation_depth_work)
- Wildlife rehabilitation Activity Labels (wildlife_rehabilitation_depth_work)
- Wildlife rehabilitation Maintenance Labels (wildlife_rehabilitation_depth_admin)
- Wildlife rehabilitation Lost Property Labels (wildlife_rehabilitation_depth_admin)
- Wildlife rehabilitation Incident Labels (wildlife_rehabilitation_depth_admin)
- Wildlife rehabilitation Event Labels (wildlife_rehabilitation_depth_admin)
- Wildlife rehabilitation Volunteer Labels (wildlife_rehabilitation_depth_admin)
- Wildlife rehabilitation Handover Labels (wildlife_rehabilitation_depth_admin)
