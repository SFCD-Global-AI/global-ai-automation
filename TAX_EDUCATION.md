# Tax education (no filing) (plan/simulation)

Grand queue increment 140, v3.1829.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `tax_education` and `education_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: file_tax_return, decide_tax_due, guarantee_refund, hold_tax_credentials.

Never: file tax return, decide tax due, guarantee refund, hold tax credentials, buy/sell/pay/send/delete.

CLI: `automation-toolkit tax-education`. Example: `examples/tax_education_demo.py`.

Scenarios:
- Calendar Labels (tax_education)
- Record Book Labels (tax_education)
- Receipt Labels (tax_education)
- Deduction Words Labels (tax_education)
- Official Channel Labels (tax_education)
- Scam Warning Labels (tax_education)
- Enrollment Labels (education_admin)
- Attendance Labels (education_admin)
- Materials Labels (education_admin)
- Trainer Labels (education_admin)
- Question Labels (education_admin)
- Feedback Labels (education_admin)
