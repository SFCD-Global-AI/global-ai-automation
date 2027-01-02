# Botanical seed exchange depth (plan/simulation)

Grand queue increment 414, v3.2103.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `botanical_seed_exchange_depth_work` and `botanical_seed_exchange_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_seed_exchange_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real botanical seed exchange system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never introduce invasive species, certify viability or distribute restricted seeds.

CLI: `automation-toolkit botanical-seed-exchange-depth`. Example: `examples/botanical_seed_exchange_depth_demo.py`.

Scenarios:
- Botanical seed exchange Intake Labels (botanical_seed_exchange_depth_work)
- Botanical seed exchange Wayfinding Labels (botanical_seed_exchange_depth_work)
- Botanical seed exchange Queue Labels (botanical_seed_exchange_depth_work)
- Botanical seed exchange Stock Labels (botanical_seed_exchange_depth_work)
- Botanical seed exchange Accessibility Labels (botanical_seed_exchange_depth_work)
- Botanical seed exchange Activity Labels (botanical_seed_exchange_depth_work)
- Botanical seed exchange Maintenance Labels (botanical_seed_exchange_depth_admin)
- Botanical seed exchange Lost Property Labels (botanical_seed_exchange_depth_admin)
- Botanical seed exchange Incident Labels (botanical_seed_exchange_depth_admin)
- Botanical seed exchange Event Labels (botanical_seed_exchange_depth_admin)
- Botanical seed exchange Volunteer Labels (botanical_seed_exchange_depth_admin)
- Botanical seed exchange Handover Labels (botanical_seed_exchange_depth_admin)
