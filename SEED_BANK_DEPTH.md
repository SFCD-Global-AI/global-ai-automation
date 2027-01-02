# Seed bank depth (plan/simulation)

Grand queue increment 412, v3.2101.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `seed_bank_depth_work` and `seed_bank_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_seed_bank_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real seed bank system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never certify viability, distribute restricted seeds or destroy accessions.

CLI: `automation-toolkit seed-bank-depth`. Example: `examples/seed_bank_depth_demo.py`.

Scenarios:
- Seed bank Intake Labels (seed_bank_depth_work)
- Seed bank Wayfinding Labels (seed_bank_depth_work)
- Seed bank Queue Labels (seed_bank_depth_work)
- Seed bank Stock Labels (seed_bank_depth_work)
- Seed bank Accessibility Labels (seed_bank_depth_work)
- Seed bank Activity Labels (seed_bank_depth_work)
- Seed bank Maintenance Labels (seed_bank_depth_admin)
- Seed bank Lost Property Labels (seed_bank_depth_admin)
- Seed bank Incident Labels (seed_bank_depth_admin)
- Seed bank Event Labels (seed_bank_depth_admin)
- Seed bank Volunteer Labels (seed_bank_depth_admin)
- Seed bank Handover Labels (seed_bank_depth_admin)
