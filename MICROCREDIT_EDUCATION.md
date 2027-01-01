# Microcredit education (no lending) (plan/simulation)

Grand queue increment 138, v3.1827.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `credit_education` and `education_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: approve_loan, collect_debt, guarantee_returns, hold_borrower_documents.

Never: approve loan, collect debt, guarantee returns, hold borrower documents, buy/sell/pay/send/delete.

CLI: `automation-toolkit microcredit-education`. Example: `examples/microcredit_education_demo.py`.

Scenarios:
- Budget Basics Labels (credit_education)
- Interest Explainer Labels (credit_education)
- Repayment Calendar Labels (credit_education)
- Group Meeting Labels (credit_education)
- Record Book Labels (credit_education)
- Scam Warning Labels (credit_education)
- Enrollment Labels (education_admin)
- Attendance Labels (education_admin)
- Materials Labels (education_admin)
- Trainer Labels (education_admin)
- Question Labels (education_admin)
- Feedback Labels (education_admin)
