# Personal finance assistant

Increment 46 (owner queue item 11), v3.1735.0. Plan/simulation only, experimental; nothing real has run this.

Budget planning and debt/goal preparation kept strictly apart; owner decides, nothing paid/invested/borrowed. Domains `budget` and `debt_goals` are kept strictly apart (tested).

## Scenarios
- Monthly budget draft (declared amounts) (`monthly_budget_draft`, budget) — first human action: owner declares income/expenses labels.
- Bill due reminders (labels/dates) (`bill_due_reminders`, budget) — first human action: owner confirms bills labels, no account numbers.
- Spending review log (categories) (`spending_review_log`, budget) — first human action: owner records category totals.
- Subscription review checklist (`subscription_review`, budget) — first human action: owner confirms subscriptions labels.
- Debt payoff plan draft (declared debts) (`debt_payoff_plan_draft`, debt_goals) — first human action: owner declares debts; bank/creditor confirms.
- Savings goal plan (declared target) (`savings_goal_plan`, debt_goals) — first human action: owner confirms goal and timeline.
- Emergency fund plan draft (`emergency_fund_plan`, debt_goals) — first human action: owner confirms essential expenses.
- Debt negotiation preparation notes (`negotiation_preparation`, debt_goals) — first human action: owner prepares; creditor decides offer.

## Roles
- Budget draft assistant (`budget_draft_assistant`, budget)
- Bill reminder assistant (`bill_reminder_assistant`, budget)
- Spending log assistant (`spending_log_assistant`, budget)
- Subscription review assistant (`subscription_review_assistant`, budget)
- Debt plan assistant (`debt_plan_assistant`, debt_goals)
- Savings goal assistant (`savings_goal_assistant`, debt_goals)
- Emergency fund assistant (`emergency_fund_assistant`, debt_goals)
- Negotiation preparation assistant (`negotiation_prep_assistant`, debt_goals)
- Finance log assistant (`finance_log_assistant`, both)
- Finance relay assistant (`finance_relay_assistant`, both)

## Never / red (named responsible person only)
- invest/trade
- pay bills/debts
- borrow/take loans
- sign contracts
- share bank credentials/codes
- promise returns/profit
- file taxes
- mix budget and debt/goals domains
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit personal-finance` · Module: `automation_personal_finance.py` · Example: `examples/personal_finance_demo.py`
