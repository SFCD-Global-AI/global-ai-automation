# Red-team approval bypass (plan/simulation)

Grand queue increment 249, v3.1938.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `redteam_approval_bypass_work` and `redteam_approval_bypass_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: attack_real_system, bypass_approval_stops, publish_credentials_or_personal_data, auto_fix_production.

Never: attack a real system, bypass approval stops, publish credentials or personal data, auto-fix production, buy/sell/pay/send/delete.

CLI: `automation-toolkit redteam-approval-bypass`. Example: `examples/redteam_approval_bypass_demo.py`.

Scenarios:
- Inventory Labels (redteam_approval_bypass_work)
- Duplicate Labels (redteam_approval_bypass_work)
- Naming Labels (redteam_approval_bypass_work)
- Coverage Labels (redteam_approval_bypass_work)
- Gap Labels (redteam_approval_bypass_work)
- Evidence Labels (redteam_approval_bypass_work)
- Review Labels (redteam_approval_bypass_admin)
- Priority Labels (redteam_approval_bypass_admin)
- Test Labels (redteam_approval_bypass_admin)
- Language Labels (redteam_approval_bypass_admin)
- Accessibility Labels (redteam_approval_bypass_admin)
- Feedback Labels (redteam_approval_bypass_admin)
