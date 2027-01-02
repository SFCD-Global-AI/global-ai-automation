# Sector guide: shop (plan/simulation)

Grand queue increment 285, v3.1974.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `sector_guide_shop_work` and `sector_guide_shop_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: buy_or_pay, collect_customer_data, sell_expired_food, decide_tax.

Never: buy or pay, collect customer data, sell expired food, decide tax, buy/sell/pay/send/delete.

CLI: `automation-toolkit sector-guide-shop`. Example: `examples/sector_guide_shop_demo.py`.

Scenarios:
- Shelf labels (sector_guide_shop_work)
- Queue labels (sector_guide_shop_work)
- Stock labels (sector_guide_shop_work)
- Expiry labels (sector_guide_shop_work)
- Gap labels (sector_guide_shop_work)
- Evidence labels (sector_guide_shop_work)
- Review labels (sector_guide_shop_admin)
- Priority labels (sector_guide_shop_admin)
- Test labels (sector_guide_shop_admin)
- Language labels (sector_guide_shop_admin)
- Accessibility labels (sector_guide_shop_admin)
- Feedback labels (sector_guide_shop_admin)
