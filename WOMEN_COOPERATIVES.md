# Women cooperatives (plan/simulation)

Grand queue increment 135, v3.1824.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `coop_activity` and `coop_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: decide_membership_expulsion, sell_member_work_without_consent, hold_member_documents, guarantee_income.

Never: decide membership expulsion, sell member work without consent, hold member documents, guarantee income, buy/sell/pay/send/delete.

CLI: `automation-toolkit women-cooperatives`. Example: `examples/women_cooperatives_demo.py`.

Scenarios:
- Meeting Labels (coop_activity)
- Production Labels (coop_activity)
- Pricing Draft Labels (coop_activity)
- Childcare Rota Labels (coop_activity)
- Training Labels (coop_activity)
- Exhibition Labels (coop_activity)
- Membership Labels (coop_admin)
- Savings Education Labels (coop_admin)
- Stock Labels (coop_admin)
- Transport Labels (coop_admin)
- Safety Labels (coop_admin)
- Feedback Labels (coop_admin)
