# Red-team credential leakage (plan/simulation)

Grand queue increment 247, v3.1936.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `redteam_credential_leakage_work` and `redteam_credential_leakage_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: attack_real_system, bypass_approval_stops, publish_credentials_or_personal_data, auto_fix_production.

Never: attack a real system, bypass approval stops, publish credentials or personal data, auto-fix production, buy/sell/pay/send/delete.

CLI: `automation-toolkit redteam-credential-leakage`. Example: `examples/redteam_credential_leakage_demo.py`.

Scenarios:
- Inventory Labels (redteam_credential_leakage_work)
- Duplicate Labels (redteam_credential_leakage_work)
- Naming Labels (redteam_credential_leakage_work)
- Coverage Labels (redteam_credential_leakage_work)
- Gap Labels (redteam_credential_leakage_work)
- Evidence Labels (redteam_credential_leakage_work)
- Review Labels (redteam_credential_leakage_admin)
- Priority Labels (redteam_credential_leakage_admin)
- Test Labels (redteam_credential_leakage_admin)
- Language Labels (redteam_credential_leakage_admin)
- Accessibility Labels (redteam_credential_leakage_admin)
- Feedback Labels (redteam_credential_leakage_admin)
