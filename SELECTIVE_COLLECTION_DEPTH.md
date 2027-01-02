# Selective collection depth (plan/simulation)

Grand queue increment 344, v3.2033.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `selective_collection_depth_work` and `selective_collection_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_selective_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real selective system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit selective-collection-depth`. Example: `examples/selective_collection_depth_demo.py`.

Scenarios:
- Selective Intake Labels (selective_collection_depth_work)
- Selective Wayfinding Labels (selective_collection_depth_work)
- Selective Queue Labels (selective_collection_depth_work)
- Selective Stock Labels (selective_collection_depth_work)
- Selective Accessibility Labels (selective_collection_depth_work)
- Selective Activity Labels (selective_collection_depth_work)
- Selective Maintenance Labels (selective_collection_depth_admin)
- Selective Lost Property Labels (selective_collection_depth_admin)
- Selective Incident Labels (selective_collection_depth_admin)
- Selective Event Labels (selective_collection_depth_admin)
- Selective Volunteer Labels (selective_collection_depth_admin)
- Selective Handover Labels (selective_collection_depth_admin)
