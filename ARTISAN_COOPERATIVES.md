# Artisan cooperatives (plan/simulation)

Grand queue increment 132, v3.1821.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `craft_production` and `coop_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: operate_dangerous_machinery_unsupervised, certify_product_safety, sell_member_work_without_consent, decide_membership_expulsion.

Never: operate dangerous machinery unsupervised, certify product safety, sell member work without consent, decide membership expulsion, buy/sell/pay/send/delete.

CLI: `automation-toolkit artisan-cooperatives`. Example: `examples/artisan_cooperatives_demo.py`.

Scenarios:
- Materials Labels (craft_production)
- Workshop Safety Labels (craft_production)
- Quality Labels (craft_production)
- Pricing Draft Labels (craft_production)
- Orders Labels (craft_production)
- Exhibition Labels (craft_production)
- Membership Labels (coop_admin)
- Meeting Labels (coop_admin)
- Stock Labels (coop_admin)
- Training Labels (coop_admin)
- Sales Record Labels (coop_admin)
- Feedback Labels (coop_admin)
