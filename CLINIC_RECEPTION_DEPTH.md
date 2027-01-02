# Clinic reception depth (plan/simulation)

Grand queue increment 355, v3.2044.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `clinic_reception_depth_work` and `clinic_reception_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_clinic_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real clinic system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; logistics only; never diagnose, treat, triage or collect patient data.

CLI: `automation-toolkit clinic-reception-depth`. Example: `examples/clinic_reception_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (clinic_reception_depth_work)
- Memorial Wayfinding Labels (clinic_reception_depth_work)
- Memorial Queue Labels (clinic_reception_depth_work)
- Memorial Stock Labels (clinic_reception_depth_work)
- Memorial Accessibility Labels (clinic_reception_depth_work)
- Memorial Activity Labels (clinic_reception_depth_work)
- Memorial Maintenance Labels (clinic_reception_depth_admin)
- Memorial Lost Property Labels (clinic_reception_depth_admin)
- Memorial Incident Labels (clinic_reception_depth_admin)
- Memorial Event Labels (clinic_reception_depth_admin)
- Memorial Volunteer Labels (clinic_reception_depth_admin)
- Memorial Handover Labels (clinic_reception_depth_admin)
