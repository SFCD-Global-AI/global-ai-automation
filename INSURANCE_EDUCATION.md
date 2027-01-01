# Insurance education (no selling) (plan/simulation)

Grand queue increment 139, v3.1828.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `insurance_education` and `education_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: sell_policy, decide_claim, guarantee_coverage, hold_original_documents.

Never: sell policy, decide claim, guarantee coverage, hold original documents, buy/sell/pay/send/delete.

CLI: `automation-toolkit insurance-education`. Example: `examples/insurance_education_demo.py`.

Scenarios:
- Risk Basics Labels (insurance_education)
- Policy Words Labels (insurance_education)
- Claim Steps Labels (insurance_education)
- Document Labels (insurance_education)
- Comparison Labels (insurance_education)
- Scam Warning Labels (insurance_education)
- Enrollment Labels (education_admin)
- Attendance Labels (education_admin)
- Materials Labels (education_admin)
- Trainer Labels (education_admin)
- Question Labels (education_admin)
- Feedback Labels (education_admin)
