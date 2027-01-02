# Railway museum depth (plan/simulation)

Grand queue increment 388, v3.2077.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `railway_museum_depth_work` and `railway_museum_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_railway_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real railway museum system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate locomotives, enter track areas or move rolling stock.

CLI: `automation-toolkit railway-museum-depth`. Example: `examples/railway_museum_depth_demo.py`.

Scenarios:
- Railway museum Intake Labels (railway_museum_depth_work)
- Railway museum Wayfinding Labels (railway_museum_depth_work)
- Railway museum Queue Labels (railway_museum_depth_work)
- Railway museum Stock Labels (railway_museum_depth_work)
- Railway museum Accessibility Labels (railway_museum_depth_work)
- Railway museum Activity Labels (railway_museum_depth_work)
- Railway museum Maintenance Labels (railway_museum_depth_admin)
- Railway museum Lost Property Labels (railway_museum_depth_admin)
- Railway museum Incident Labels (railway_museum_depth_admin)
- Railway museum Event Labels (railway_museum_depth_admin)
- Railway museum Volunteer Labels (railway_museum_depth_admin)
- Railway museum Handover Labels (railway_museum_depth_admin)
