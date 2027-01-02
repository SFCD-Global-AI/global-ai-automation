# Sector guide: market (plan/simulation)

Grand queue increment 280, v3.1969.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_market_work` and `sector_guide_market_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: decide_license, sell_expired_food, collect_customer_data, bypass_approval_stops.

Never: decide license, sell expired food, collect customer data, bypass approval stops, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-market`. Example: `examples/sector_guide_market_demo.py`.

Scenarios:
- Stall labels (sector_guide_market_work)
- Price labels (sector_guide_market_work)
- Stock labels (sector_guide_market_work)
- Waste labels (sector_guide_market_work)
- Gap labels (sector_guide_market_work)
- Evidence labels (sector_guide_market_work)
- Review labels (sector_guide_market_admin)
- Priority labels (sector_guide_market_admin)
- Test labels (sector_guide_market_admin)
- Language labels (sector_guide_market_admin)
- Accessibility labels (sector_guide_market_admin)
- Feedback labels (sector_guide_market_admin)
