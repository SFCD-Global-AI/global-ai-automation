# Legal aid intake labels (plan/simulation)

Grand queue increment 141, v3.1830.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `intake_labels` and `legal_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: give_legal_advice, represent_in_court, hold_original_documents, guarantee_case_outcome.

Never: give legal advice, represent in court, hold original documents, guarantee case outcome, buy/sell/pay/send/delete.

CLI: `automation-toolkit legal-aid-intake`. Example: `examples/legal_aid_intake_demo.py`.

Scenarios:
- Welcome Labels (intake_labels)
- Consent Labels (intake_labels)
- Document Copy Labels (intake_labels)
- Deadline Labels (intake_labels)
- Interpreter Labels (intake_labels)
- Referral Labels (intake_labels)
- Appointment Labels (legal_admin)
- Waiting Labels (legal_admin)
- Materials Labels (legal_admin)
- Volunteer Labels (legal_admin)
- Privacy Labels (legal_admin)
- Feedback Labels (legal_admin)
