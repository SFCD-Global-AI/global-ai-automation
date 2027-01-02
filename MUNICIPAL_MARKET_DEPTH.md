# Municipal market depth (plan/simulation)

Grand queue increment 351, v3.2040.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `municipal_market_depth_work` and `municipal_market_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_municipal_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real municipal system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit municipal-market-depth`. Example: `examples/municipal_market_depth_demo.py`.

Scenarios:
- Municipal Intake Labels (municipal_market_depth_work)
- Municipal Wayfinding Labels (municipal_market_depth_work)
- Municipal Queue Labels (municipal_market_depth_work)
- Municipal Stock Labels (municipal_market_depth_work)
- Municipal Accessibility Labels (municipal_market_depth_work)
- Municipal Activity Labels (municipal_market_depth_work)
- Municipal Maintenance Labels (municipal_market_depth_admin)
- Municipal Lost Property Labels (municipal_market_depth_admin)
- Municipal Incident Labels (municipal_market_depth_admin)
- Municipal Event Labels (municipal_market_depth_admin)
- Municipal Volunteer Labels (municipal_market_depth_admin)
- Municipal Handover Labels (municipal_market_depth_admin)
