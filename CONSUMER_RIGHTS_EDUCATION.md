# Consumer rights education (plan/simulation)

Grand queue increment 142, v3.1831.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `rights_education` and `education_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: file_complaint_for_person, decide_refund, guarantee_refund, hold_consumer_documents.

Never: file complaint for person, decide refund, guarantee refund, hold consumer documents, buy/sell/pay/send/delete.

CLI: `automation-toolkit consumer-rights-education`. Example: `examples/consumer_rights_education_demo.py`.

Scenarios:
- Receipt Labels (rights_education)
- Warranty Words Labels (rights_education)
- Complaint Steps Labels (rights_education)
- Official Channel Labels (rights_education)
- Scam Warning Labels (rights_education)
- Cooling Off Labels (rights_education)
- Enrollment Labels (education_admin)
- Attendance Labels (education_admin)
- Materials Labels (education_admin)
- Trainer Labels (education_admin)
- Question Labels (education_admin)
- Feedback Labels (education_admin)
