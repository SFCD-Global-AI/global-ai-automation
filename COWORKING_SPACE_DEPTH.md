# Coworking space depth (plan/simulation)

Grand queue increment 374, v3.2063.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `coworking_space_depth_work` and `coworking_space_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_coworking_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real coworking system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never collect member data, decide refunds or repair gas or electrical.

CLI: `automation-toolkit coworking-space-depth`. Example: `examples/coworking_space_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (coworking_space_depth_work)
- Memorial Wayfinding Labels (coworking_space_depth_work)
- Memorial Queue Labels (coworking_space_depth_work)
- Memorial Stock Labels (coworking_space_depth_work)
- Memorial Accessibility Labels (coworking_space_depth_work)
- Memorial Activity Labels (coworking_space_depth_work)
- Memorial Maintenance Labels (coworking_space_depth_admin)
- Memorial Lost Property Labels (coworking_space_depth_admin)
- Memorial Incident Labels (coworking_space_depth_admin)
- Memorial Event Labels (coworking_space_depth_admin)
- Memorial Volunteer Labels (coworking_space_depth_admin)
- Memorial Handover Labels (coworking_space_depth_admin)
