# Veterinary clinic depth (plan/simulation)

Grand queue increment 357, v3.2046.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `veterinary_clinic_depth_work` and `veterinary_clinic_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_veterinary_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real veterinary system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never diagnose, treat, medicate or operate on animals; veterinarian responsible.

CLI: `automation-toolkit veterinary-clinic-depth`. Example: `examples/veterinary_clinic_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (veterinary_clinic_depth_work)
- Memorial Wayfinding Labels (veterinary_clinic_depth_work)
- Memorial Queue Labels (veterinary_clinic_depth_work)
- Memorial Stock Labels (veterinary_clinic_depth_work)
- Memorial Accessibility Labels (veterinary_clinic_depth_work)
- Memorial Activity Labels (veterinary_clinic_depth_work)
- Memorial Maintenance Labels (veterinary_clinic_depth_admin)
- Memorial Lost Property Labels (veterinary_clinic_depth_admin)
- Memorial Incident Labels (veterinary_clinic_depth_admin)
- Memorial Event Labels (veterinary_clinic_depth_admin)
- Memorial Volunteer Labels (veterinary_clinic_depth_admin)
- Memorial Handover Labels (veterinary_clinic_depth_admin)
