# Fish market depth (plan/simulation)

Grand queue increment 363, v3.2052.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `fish_market_depth_work` and `fish_market_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_fish_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real fish market system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never decide food safety, serve spoiled fish or handle hazardous waste.

CLI: `automation-toolkit fish-market-depth`. Example: `examples/fish_market_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (fish_market_depth_work)
- Memorial Wayfinding Labels (fish_market_depth_work)
- Memorial Queue Labels (fish_market_depth_work)
- Memorial Stock Labels (fish_market_depth_work)
- Memorial Accessibility Labels (fish_market_depth_work)
- Memorial Activity Labels (fish_market_depth_work)
- Memorial Maintenance Labels (fish_market_depth_admin)
- Memorial Lost Property Labels (fish_market_depth_admin)
- Memorial Incident Labels (fish_market_depth_admin)
- Memorial Event Labels (fish_market_depth_admin)
- Memorial Volunteer Labels (fish_market_depth_admin)
- Memorial Handover Labels (fish_market_depth_admin)
