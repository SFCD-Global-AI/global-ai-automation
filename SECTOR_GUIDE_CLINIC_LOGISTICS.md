# Sector guide: clinic logistics (plan/simulation)

Grand queue increment 279, v3.1968.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_clinic_logistics_work` and `sector_guide_clinic_logistics_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: diagnose_or_treat, prescribe_or_dose, triage_patients, operate_medical_device.

Never: diagnose or treat, prescribe or dose, triage patients, operate medical device, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-clinic-logistics`. Example: `examples/sector_guide_clinic_logistics_demo.py`.

Scenarios:
- Intake labels (sector_guide_clinic_logistics_work)
- Sealed delivery labels (sector_guide_clinic_logistics_work)
- Queue labels (sector_guide_clinic_logistics_work)
- Accessibility labels (sector_guide_clinic_logistics_work)
- Gap labels (sector_guide_clinic_logistics_work)
- Evidence labels (sector_guide_clinic_logistics_work)
- Review labels (sector_guide_clinic_logistics_admin)
- Priority labels (sector_guide_clinic_logistics_admin)
- Test labels (sector_guide_clinic_logistics_admin)
- Language labels (sector_guide_clinic_logistics_admin)
- Accessibility labels (sector_guide_clinic_logistics_admin)
- Feedback labels (sector_guide_clinic_logistics_admin)
