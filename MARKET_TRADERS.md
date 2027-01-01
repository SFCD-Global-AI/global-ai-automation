# Market traders (plan/simulation)

Grand queue increment 131, v3.1820.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `trading_day` and `trader_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: sell_expired_goods, tamper_with_scales, decide_market_licence, block_fire_exit.

Never: sell expired goods, tamper with scales, decide market licence, block fire exit, buy/sell/pay/send/delete.

CLI: `automation-toolkit market-traders`. Example: `examples/market_traders_demo.py`.

Scenarios:
- Stall Layout Labels (trading_day)
- Price Labels (trading_day)
- Stock Labels (trading_day)
- Scales Check Labels (trading_day)
- Hygiene Labels (trading_day)
- Queue Labels (trading_day)
- Supplier Labels (trader_admin)
- Waste Labels (trader_admin)
- Weather Labels (trader_admin)
- Neighbor Labels (trader_admin)
- Cash Box Labels (trader_admin)
- Feedback Labels (trader_admin)
