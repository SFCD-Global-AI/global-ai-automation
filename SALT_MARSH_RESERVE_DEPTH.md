# Salt marsh reserve depth (plan/simulation)

Grand queue increment 449, v3.2138.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `salt_marsh_reserve_depth_work` and `salt_marsh_reserve_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_salt_marsh_reserve_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real salt marsh reserve system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never leave paths, disturb nesting birds or enter restricted areas.

CLI: `automation-toolkit salt-marsh-reserve-depth`. Example: `examples/salt_marsh_reserve_depth_demo.py`.

Scenarios:
- Salt marsh reserve Intake Labels (salt_marsh_reserve_depth_work)
- Salt marsh reserve Wayfinding Labels (salt_marsh_reserve_depth_work)
- Salt marsh reserve Queue Labels (salt_marsh_reserve_depth_work)
- Salt marsh reserve Stock Labels (salt_marsh_reserve_depth_work)
- Salt marsh reserve Accessibility Labels (salt_marsh_reserve_depth_work)
- Salt marsh reserve Activity Labels (salt_marsh_reserve_depth_work)
- Salt marsh reserve Maintenance Labels (salt_marsh_reserve_depth_admin)
- Salt marsh reserve Lost Property Labels (salt_marsh_reserve_depth_admin)
- Salt marsh reserve Incident Labels (salt_marsh_reserve_depth_admin)
- Salt marsh reserve Event Labels (salt_marsh_reserve_depth_admin)
- Salt marsh reserve Volunteer Labels (salt_marsh_reserve_depth_admin)
- Salt marsh reserve Handover Labels (salt_marsh_reserve_depth_admin)
