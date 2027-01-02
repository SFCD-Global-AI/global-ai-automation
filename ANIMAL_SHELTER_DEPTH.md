# Animal shelter depth (plan/simulation)

Grand queue increment 358, v3.2047.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `animal_shelter_depth_work` and `animal_shelter_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_animal_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real shelter system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never decide adoption, euthanasia, treatment or handle dangerous animals.

CLI: `automation-toolkit animal-shelter-depth`. Example: `examples/animal_shelter_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (animal_shelter_depth_work)
- Memorial Wayfinding Labels (animal_shelter_depth_work)
- Memorial Queue Labels (animal_shelter_depth_work)
- Memorial Stock Labels (animal_shelter_depth_work)
- Memorial Accessibility Labels (animal_shelter_depth_work)
- Memorial Activity Labels (animal_shelter_depth_work)
- Memorial Maintenance Labels (animal_shelter_depth_admin)
- Memorial Lost Property Labels (animal_shelter_depth_admin)
- Memorial Incident Labels (animal_shelter_depth_admin)
- Memorial Event Labels (animal_shelter_depth_admin)
- Memorial Volunteer Labels (animal_shelter_depth_admin)
- Memorial Handover Labels (animal_shelter_depth_admin)
