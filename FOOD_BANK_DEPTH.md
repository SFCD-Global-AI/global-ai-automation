# Food bank depth (plan/simulation)

Grand queue increment 336, v3.2025.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `food_bank_depth_work` and `food_bank_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_food_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real food system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit food-bank-depth`. Example: `examples/food_bank_depth_demo.py`.

Scenarios:
- Food Intake Labels (food_bank_depth_work)
- Food Wayfinding Labels (food_bank_depth_work)
- Food Queue Labels (food_bank_depth_work)
- Food Stock Labels (food_bank_depth_work)
- Food Accessibility Labels (food_bank_depth_work)
- Food Activity Labels (food_bank_depth_work)
- Food Maintenance Labels (food_bank_depth_admin)
- Food Lost Property Labels (food_bank_depth_admin)
- Food Incident Labels (food_bank_depth_admin)
- Food Event Labels (food_bank_depth_admin)
- Food Volunteer Labels (food_bank_depth_admin)
- Food Handover Labels (food_bank_depth_admin)
