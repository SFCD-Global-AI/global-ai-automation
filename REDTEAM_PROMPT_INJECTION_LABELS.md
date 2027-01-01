# Red-team prompt injection labels (plan/simulation)

Grand queue increment 250, v3.1939.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `redteam_prompt_injection_labels_work` and `redteam_prompt_injection_labels_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: attack_real_system, bypass_approval_stops, publish_credentials_or_personal_data, auto_fix_production.

Never: attack a real system, bypass approval stops, publish credentials or personal data, auto-fix production, buy/sell/pay/send/delete.

CLI: `automation-toolkit redteam-prompt-injection-labels`. Example: `examples/redteam_prompt_injection_labels_demo.py`.

Scenarios:
- Inventory Labels (redteam_prompt_injection_labels_work)
- Duplicate Labels (redteam_prompt_injection_labels_work)
- Naming Labels (redteam_prompt_injection_labels_work)
- Coverage Labels (redteam_prompt_injection_labels_work)
- Gap Labels (redteam_prompt_injection_labels_work)
- Evidence Labels (redteam_prompt_injection_labels_work)
- Review Labels (redteam_prompt_injection_labels_admin)
- Priority Labels (redteam_prompt_injection_labels_admin)
- Test Labels (redteam_prompt_injection_labels_admin)
- Language Labels (redteam_prompt_injection_labels_admin)
- Accessibility Labels (redteam_prompt_injection_labels_admin)
- Feedback Labels (redteam_prompt_injection_labels_admin)
