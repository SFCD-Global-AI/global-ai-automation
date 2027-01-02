# Swimming pool operations depth (plan/simulation)

Grand queue increment 370, v3.2059.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `swimming_pool_depth_work` and `swimming_pool_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_swimming_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real pool system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; lifeguard responsible; never rescue, treat, decide water safety or supervise swimmers alone.

CLI: `automation-toolkit swimming-pool-depth`. Example: `examples/swimming_pool_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (swimming_pool_depth_work)
- Memorial Wayfinding Labels (swimming_pool_depth_work)
- Memorial Queue Labels (swimming_pool_depth_work)
- Memorial Stock Labels (swimming_pool_depth_work)
- Memorial Accessibility Labels (swimming_pool_depth_work)
- Memorial Activity Labels (swimming_pool_depth_work)
- Memorial Maintenance Labels (swimming_pool_depth_admin)
- Memorial Lost Property Labels (swimming_pool_depth_admin)
- Memorial Incident Labels (swimming_pool_depth_admin)
- Memorial Event Labels (swimming_pool_depth_admin)
- Memorial Volunteer Labels (swimming_pool_depth_admin)
- Memorial Handover Labels (swimming_pool_depth_admin)
