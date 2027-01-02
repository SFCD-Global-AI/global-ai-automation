# Ancient woodland depth (plan/simulation)

Grand queue increment 460, v3.2149.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `ancient_woodland_depth_work` and `ancient_woodland_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_ancient_woodland_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real ancient woodland system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never cut trees, light fires or remove deadwood habitat.

CLI: `automation-toolkit ancient-woodland-depth`. Example: `examples/ancient_woodland_depth_demo.py`.

Scenarios:
- Ancient woodland Intake Labels (ancient_woodland_depth_work)
- Ancient woodland Wayfinding Labels (ancient_woodland_depth_work)
- Ancient woodland Queue Labels (ancient_woodland_depth_work)
- Ancient woodland Stock Labels (ancient_woodland_depth_work)
- Ancient woodland Accessibility Labels (ancient_woodland_depth_work)
- Ancient woodland Activity Labels (ancient_woodland_depth_work)
- Ancient woodland Maintenance Labels (ancient_woodland_depth_admin)
- Ancient woodland Lost Property Labels (ancient_woodland_depth_admin)
- Ancient woodland Incident Labels (ancient_woodland_depth_admin)
- Ancient woodland Event Labels (ancient_woodland_depth_admin)
- Ancient woodland Volunteer Labels (ancient_woodland_depth_admin)
- Ancient woodland Handover Labels (ancient_woodland_depth_admin)
