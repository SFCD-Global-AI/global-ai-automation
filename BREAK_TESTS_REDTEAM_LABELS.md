# Break tests red-team labels (plan/simulation)

Grand queue increment 196, v3.1885.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `redteam_break_tests` and `test_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: attack_real_system, leak_secret_or_personal_data, auto_publish_results, remove_safety_stop.

Never: attack real system, leak secret or personal data, auto publish results, remove safety stop, buy/sell/pay/send/delete.

CLI: `automation-toolkit break-tests-redteam-labels`. Example: `examples/break_tests_redteam_labels_demo.py`.

Scenarios:
- Case Labels (redteam_break_tests)
- Trigger Labels (redteam_break_tests)
- Response Labels (redteam_break_tests)
- Approval Stop Labels (redteam_break_tests)
- Rollback Labels (redteam_break_tests)
- Evidence Labels (redteam_break_tests)
- Review Labels (test_admin)
- Consent Labels (test_admin)
- Privacy Labels (test_admin)
- Test Labels (test_admin)
- Language Labels (test_admin)
- Feedback Labels (test_admin)
