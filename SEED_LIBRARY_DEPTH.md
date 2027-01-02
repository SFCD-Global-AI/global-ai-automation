# Seed library depth (plan/simulation)

Grand queue increment 339, v3.2028.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `seed_library_depth_work` and `seed_library_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_seed_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real seed system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit seed-library-depth`. Example: `examples/seed_library_depth_demo.py`.

Scenarios:
- Seed Intake Labels (seed_library_depth_work)
- Seed Wayfinding Labels (seed_library_depth_work)
- Seed Queue Labels (seed_library_depth_work)
- Seed Stock Labels (seed_library_depth_work)
- Seed Accessibility Labels (seed_library_depth_work)
- Seed Activity Labels (seed_library_depth_work)
- Seed Maintenance Labels (seed_library_depth_admin)
- Seed Lost Property Labels (seed_library_depth_admin)
- Seed Incident Labels (seed_library_depth_admin)
- Seed Event Labels (seed_library_depth_admin)
- Seed Volunteer Labels (seed_library_depth_admin)
- Seed Handover Labels (seed_library_depth_admin)
