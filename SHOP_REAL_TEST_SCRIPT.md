# Shop real-test script with evidence form (plan/simulation)

Grand queue increment 125, v3.1814.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `shop_script` and `shop_evidence` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: buy_stock_automatically, pay_supplier, decide_tax_or_accounts, track_customers.

Never: buy stock automatically, pay suppliers, decide tax/accounts, track customers, buy/sell/pay/send/delete.

CLI: `automation-toolkit shop-real-test-script`. Example: `examples/shop_real_test_script_demo.py`.

Scenarios:
- Shelf Task Labels (shop_script)
- Queue Task Labels (shop_script)
- Sign Task Labels (shop_script)
- Stock Count Labels (shop_script)
- Closing Checklist Labels (shop_script)
- Accessibility Task Labels (shop_script)
- Photo Evidence Labels (shop_evidence)
- Video Evidence Labels (shop_evidence)
- Timing Labels (shop_evidence)
- Owner Feedback Labels (shop_evidence)
- Customer Safety Labels (shop_evidence)
- Return Form Labels (shop_evidence)
