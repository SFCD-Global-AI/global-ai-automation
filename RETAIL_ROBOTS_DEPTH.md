# Retail robots depth (plan/simulation)

Grand queue increment 319, v3.2008.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `retail_robots_depth_work` and `retail_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: buy_or_pay, collect_customer_data, sell_expired_food, decide_tax.

Never: buy or pay, collect customer data, sell expired food, decide tax, buy/sell/pay/send/delete.

CLI: `automation-toolkit retail-robots-depth`. Example: `examples/retail_robots_depth_demo.py`.

Scenarios:
- Shelf Replenishment labels (retail_robots_depth_work)
- Queue labels (retail_robots_depth_work)
- Opening Sign labels (retail_robots_depth_work)
- Accessible Counter labels (retail_robots_depth_work)
- Stock labels (retail_robots_depth_work)
- Order Draft labels (retail_robots_depth_work)
- Cash Close labels (retail_robots_depth_admin)
- Expiry labels (retail_robots_depth_admin)
- Display labels (retail_robots_depth_admin)
- Return labels (retail_robots_depth_admin)
- Incident labels (retail_robots_depth_admin)
- Handover labels (retail_robots_depth_admin)
