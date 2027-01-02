# Hospital logistics depth (plan/simulation)

Grand queue increment 303, v3.1992.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `hospital_logistics_depth_work` and `hospital_logistics_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: diagnose_or_treat, administer_medication, operate_medical_device, lift_patient.

Never: diagnose or treat, administer medication, operate medical device, lift patient, buy/sell/pay/send/delete.

CLI: `automation-toolkit hospital-logistics-depth`. Example: `examples/hospital_logistics_depth_demo.py`.

Scenarios:
- Ward Delivery labels (hospital_logistics_depth_work)
- Sealed Sample labels (hospital_logistics_depth_work)
- Sealed Pharmacy labels (hospital_logistics_depth_work)
- Meal Linen labels (hospital_logistics_depth_work)
- Uv Empty Room labels (hospital_logistics_depth_work)
- Wayfinding labels (hospital_logistics_depth_work)
- Telepresence labels (hospital_logistics_depth_admin)
- Emergency Equipment labels (hospital_logistics_depth_admin)
- Sealed Waste labels (hospital_logistics_depth_admin)
- Inventory labels (hospital_logistics_depth_admin)
- Incident labels (hospital_logistics_depth_admin)
- Handover labels (hospital_logistics_depth_admin)
