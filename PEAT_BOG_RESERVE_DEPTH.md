# Peat bog reserve depth (plan/simulation)

Grand queue increment 447, v3.2136.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `peat_bog_reserve_depth_work` and `peat_bog_reserve_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_peat_bog_reserve_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real peat bog reserve system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never leave paths, dig peat or light fires.

CLI: `automation-toolkit peat-bog-reserve-depth`. Example: `examples/peat_bog_reserve_depth_demo.py`.

Scenarios:
- Peat bog reserve Intake Labels (peat_bog_reserve_depth_work)
- Peat bog reserve Wayfinding Labels (peat_bog_reserve_depth_work)
- Peat bog reserve Queue Labels (peat_bog_reserve_depth_work)
- Peat bog reserve Stock Labels (peat_bog_reserve_depth_work)
- Peat bog reserve Accessibility Labels (peat_bog_reserve_depth_work)
- Peat bog reserve Activity Labels (peat_bog_reserve_depth_work)
- Peat bog reserve Maintenance Labels (peat_bog_reserve_depth_admin)
- Peat bog reserve Lost Property Labels (peat_bog_reserve_depth_admin)
- Peat bog reserve Incident Labels (peat_bog_reserve_depth_admin)
- Peat bog reserve Event Labels (peat_bog_reserve_depth_admin)
- Peat bog reserve Volunteer Labels (peat_bog_reserve_depth_admin)
- Peat bog reserve Handover Labels (peat_bog_reserve_depth_admin)
