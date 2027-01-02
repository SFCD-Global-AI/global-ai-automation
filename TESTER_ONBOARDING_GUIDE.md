# Tester onboarding guide (plan/simulation)

Grand queue increment 297, v3.1986.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `tester_onboarding_guide_work` and `tester_onboarding_guide_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: collect_personal_data, pressure_tester, claim_real_world_proof, publish_feedback_without_consent.

Never: collect personal data, pressure tester, claim real-world proof, publish feedback without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit tester-onboarding-guide`. Example: `examples/tester_onboarding_guide_demo.py`.

Scenarios:
- Audience labels (tester_onboarding_guide_work)
- Consent labels (tester_onboarding_guide_work)
- Ten Minute Script labels (tester_onboarding_guide_work)
- Accessibility Need labels (tester_onboarding_guide_work)
- Language labels (tester_onboarding_guide_work)
- Evidence labels (tester_onboarding_guide_work)
- Safety Brief labels (tester_onboarding_guide_admin)
- Feedback Form labels (tester_onboarding_guide_admin)
- Support labels (tester_onboarding_guide_admin)
- Privacy labels (tester_onboarding_guide_admin)
- Completion labels (tester_onboarding_guide_admin)
- Followup labels (tester_onboarding_guide_admin)
