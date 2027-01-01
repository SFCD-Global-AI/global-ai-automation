# Youth cooperatives (plan/simulation)

Grand queue increment 136, v3.1825.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `coop_activity` and `coop_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: supervise_minors_alone, decide_membership_expulsion, hold_member_documents, guarantee_income.

Never: supervise minors alone, decide membership expulsion, hold member documents, guarantee income, buy/sell/pay/send/delete.

CLI: `automation-toolkit youth-cooperatives`. Example: `examples/youth_cooperatives_demo.py`.

Scenarios:
- Meeting Labels (coop_activity)
- Project Labels (coop_activity)
- Training Labels (coop_activity)
- Mentor Labels (coop_activity)
- Exhibition Labels (coop_activity)
- Safety Labels (coop_activity)
- Membership Labels (coop_admin)
- Guardian Consent Labels (coop_admin)
- Stock Labels (coop_admin)
- Transport Labels (coop_admin)
- Budget Draft Labels (coop_admin)
- Feedback Labels (coop_admin)
