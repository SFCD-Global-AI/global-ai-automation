# Tenant rights education (plan/simulation)

Grand queue increment 143, v3.1832.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `rights_education` and `education_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: decide_eviction, sign_lease_for_tenant, guarantee_housing_outcome, hold_tenant_documents.

Never: decide eviction, sign lease for tenant, guarantee housing outcome, hold tenant documents, buy/sell/pay/send/delete.

CLI: `automation-toolkit tenant-rights-education`. Example: `examples/tenant_rights_education_demo.py`.

Scenarios:
- Lease Words Labels (rights_education)
- Rent Receipt Labels (rights_education)
- Repair Request Labels (rights_education)
- Deposit Labels (rights_education)
- Notice Labels (rights_education)
- Official Channel Labels (rights_education)
- Enrollment Labels (education_admin)
- Attendance Labels (education_admin)
- Materials Labels (education_admin)
- Trainer Labels (education_admin)
- Question Labels (education_admin)
- Feedback Labels (education_admin)
