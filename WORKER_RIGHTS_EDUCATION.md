# Worker rights education (plan/simulation)

Grand queue increment 144, v3.1833.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `rights_education` and `education_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: decide_labor_case, sign_contract_for_worker, guarantee_job_outcome, hold_worker_documents.

Never: decide labor case, sign contract for worker, guarantee job outcome, hold worker documents, buy/sell/pay/send/delete.

CLI: `automation-toolkit worker-rights-education`. Example: `examples/worker_rights_education_demo.py`.

Scenarios:
- Contract Words Labels (rights_education)
- Payslip Labels (rights_education)
- Hours Labels (rights_education)
- Safety Labels (rights_education)
- Union Info Labels (rights_education)
- Official Channel Labels (rights_education)
- Enrollment Labels (education_admin)
- Attendance Labels (education_admin)
- Materials Labels (education_admin)
- Trainer Labels (education_admin)
- Question Labels (education_admin)
- Feedback Labels (education_admin)
