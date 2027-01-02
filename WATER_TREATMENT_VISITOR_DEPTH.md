# Water treatment visitor depth (plan/simulation)

Grand queue increment 409, v3.2098.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `water_treatment_visitor_depth_work` and `water_treatment_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_water_treatment_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real water treatment visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate treatment systems, dose chemicals or enter restricted areas.

CLI: `automation-toolkit water-treatment-visitor-depth`. Example: `examples/water_treatment_visitor_depth_demo.py`.

Scenarios:
- Water treatment visitor Intake Labels (water_treatment_visitor_depth_work)
- Water treatment visitor Wayfinding Labels (water_treatment_visitor_depth_work)
- Water treatment visitor Queue Labels (water_treatment_visitor_depth_work)
- Water treatment visitor Stock Labels (water_treatment_visitor_depth_work)
- Water treatment visitor Accessibility Labels (water_treatment_visitor_depth_work)
- Water treatment visitor Activity Labels (water_treatment_visitor_depth_work)
- Water treatment visitor Maintenance Labels (water_treatment_visitor_depth_admin)
- Water treatment visitor Lost Property Labels (water_treatment_visitor_depth_admin)
- Water treatment visitor Incident Labels (water_treatment_visitor_depth_admin)
- Water treatment visitor Event Labels (water_treatment_visitor_depth_admin)
- Water treatment visitor Volunteer Labels (water_treatment_visitor_depth_admin)
- Water treatment visitor Handover Labels (water_treatment_visitor_depth_admin)
