# Pharmacy logistics depth (plan/simulation)

Grand queue increment 356, v3.2045.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `pharmacy_logistics_depth_work` and `pharmacy_logistics_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_pharmacy_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real pharmacy system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; sealed logistics only; never dispense, dose, substitute medicine or collect patient data.

CLI: `automation-toolkit pharmacy-logistics-depth`. Example: `examples/pharmacy_logistics_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (pharmacy_logistics_depth_work)
- Memorial Wayfinding Labels (pharmacy_logistics_depth_work)
- Memorial Queue Labels (pharmacy_logistics_depth_work)
- Memorial Stock Labels (pharmacy_logistics_depth_work)
- Memorial Accessibility Labels (pharmacy_logistics_depth_work)
- Memorial Activity Labels (pharmacy_logistics_depth_work)
- Memorial Maintenance Labels (pharmacy_logistics_depth_admin)
- Memorial Lost Property Labels (pharmacy_logistics_depth_admin)
- Memorial Incident Labels (pharmacy_logistics_depth_admin)
- Memorial Event Labels (pharmacy_logistics_depth_admin)
- Memorial Volunteer Labels (pharmacy_logistics_depth_admin)
- Memorial Handover Labels (pharmacy_logistics_depth_admin)
