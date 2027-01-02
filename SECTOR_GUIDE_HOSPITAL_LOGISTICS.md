# Sector guide: hospital logistics (plan/simulation)

Grand queue increment 286, v3.1975.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_hospital_logistics_work` and `sector_guide_hospital_logistics_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: diagnose_or_treat, administer_medication, operate_medical_device, triage_patients.

Never: diagnose or treat, administer medication, operate medical device, triage patients, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-hospital-logistics`. Example: `examples/sector_guide_hospital_logistics_demo.py`.

Scenarios:
- Ward labels (sector_guide_hospital_logistics_work)
- Sealed sample labels (sector_guide_hospital_logistics_work)
- Pharmacy labels (sector_guide_hospital_logistics_work)
- Meal labels (sector_guide_hospital_logistics_work)
- Gap labels (sector_guide_hospital_logistics_work)
- Evidence labels (sector_guide_hospital_logistics_work)
- Review labels (sector_guide_hospital_logistics_admin)
- Priority labels (sector_guide_hospital_logistics_admin)
- Test labels (sector_guide_hospital_logistics_admin)
- Language labels (sector_guide_hospital_logistics_admin)
- Accessibility labels (sector_guide_hospital_logistics_admin)
- Feedback labels (sector_guide_hospital_logistics_admin)
