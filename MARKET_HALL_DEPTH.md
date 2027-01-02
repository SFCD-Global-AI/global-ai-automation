# Market hall depth (plan/simulation)

Grand queue increment 335, v3.2024.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `market_hall_depth_work` and `market_hall_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_market_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real market system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit market-hall-depth`. Example: `examples/market_hall_depth_demo.py`.

Scenarios:
- Market Intake Labels (market_hall_depth_work)
- Market Wayfinding Labels (market_hall_depth_work)
- Market Queue Labels (market_hall_depth_work)
- Market Stock Labels (market_hall_depth_work)
- Market Accessibility Labels (market_hall_depth_work)
- Market Activity Labels (market_hall_depth_work)
- Market Maintenance Labels (market_hall_depth_admin)
- Market Lost Property Labels (market_hall_depth_admin)
- Market Incident Labels (market_hall_depth_admin)
- Market Event Labels (market_hall_depth_admin)
- Market Volunteer Labels (market_hall_depth_admin)
- Market Handover Labels (market_hall_depth_admin)
