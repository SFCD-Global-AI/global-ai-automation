# Tester feedback triage depth (plan/simulation)

Grand queue increment 298, v3.1987.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `tester_feedback_triage_depth_work` and `tester_feedback_triage_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: publish_personal_data, dismiss_safety_report, auto_close_feedback, contact_without_consent.

Never: publish personal data, dismiss safety report, auto-close feedback, contact without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit tester-feedback-triage-depth`. Example: `examples/tester_feedback_triage_depth_demo.py`.

Scenarios:
- Bug labels (tester_feedback_triage_depth_work)
- Safety labels (tester_feedback_triage_depth_work)
- Usability labels (tester_feedback_triage_depth_work)
- Translation labels (tester_feedback_triage_depth_work)
- Accessibility labels (tester_feedback_triage_depth_work)
- Duplicate labels (tester_feedback_triage_depth_work)
- Priority labels (tester_feedback_triage_depth_admin)
- Reproduction labels (tester_feedback_triage_depth_admin)
- Owner Review labels (tester_feedback_triage_depth_admin)
- Response Draft labels (tester_feedback_triage_depth_admin)
- Closure labels (tester_feedback_triage_depth_admin)
- Trend labels (tester_feedback_triage_depth_admin)
