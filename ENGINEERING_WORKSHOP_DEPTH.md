# Engineering workshop depth (plan/simulation)

Grand queue increment 402, v3.2091.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `engineering_workshop_depth_work` and `engineering_workshop_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_engineering_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real engineering workshop system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate machinery, weld or certify fabricated parts.

CLI: `automation-toolkit engineering-workshop-depth`. Example: `examples/engineering_workshop_depth_demo.py`.

Scenarios:
- Engineering workshop Intake Labels (engineering_workshop_depth_work)
- Engineering workshop Wayfinding Labels (engineering_workshop_depth_work)
- Engineering workshop Queue Labels (engineering_workshop_depth_work)
- Engineering workshop Stock Labels (engineering_workshop_depth_work)
- Engineering workshop Accessibility Labels (engineering_workshop_depth_work)
- Engineering workshop Activity Labels (engineering_workshop_depth_work)
- Engineering workshop Maintenance Labels (engineering_workshop_depth_admin)
- Engineering workshop Lost Property Labels (engineering_workshop_depth_admin)
- Engineering workshop Incident Labels (engineering_workshop_depth_admin)
- Engineering workshop Event Labels (engineering_workshop_depth_admin)
- Engineering workshop Volunteer Labels (engineering_workshop_depth_admin)
- Engineering workshop Handover Labels (engineering_workshop_depth_admin)
