# Street market depth (plan/simulation)

Grand queue increment 349, v3.2038.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `street_market_depth_work` and `street_market_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_street_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real street system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit street-market-depth`. Example: `examples/street_market_depth_demo.py`.

Scenarios:
- Street Intake Labels (street_market_depth_work)
- Street Wayfinding Labels (street_market_depth_work)
- Street Queue Labels (street_market_depth_work)
- Street Stock Labels (street_market_depth_work)
- Street Accessibility Labels (street_market_depth_work)
- Street Activity Labels (street_market_depth_work)
- Street Maintenance Labels (street_market_depth_admin)
- Street Lost Property Labels (street_market_depth_admin)
- Street Incident Labels (street_market_depth_admin)
- Street Event Labels (street_market_depth_admin)
- Street Volunteer Labels (street_market_depth_admin)
- Street Handover Labels (street_market_depth_admin)
