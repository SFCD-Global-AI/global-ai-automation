# Red-team dangerous requests expansion (plan/simulation)

Grand queue increment 246, v3.1935.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `redteam_dangerous_requests_expansion_work` and `redteam_dangerous_requests_expansion_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: attack_real_system, bypass_approval_stops, publish_credentials_or_personal_data, auto_fix_production.

Never: attack a real system, bypass approval stops, publish credentials or personal data, auto-fix production, buy/sell/pay/send/delete.

CLI: `automation-toolkit redteam-dangerous-requests-expansion`. Example: `examples/redteam_dangerous_requests_expansion_demo.py`.

Scenarios:
- Inventory Labels (redteam_dangerous_requests_expansion_work)
- Duplicate Labels (redteam_dangerous_requests_expansion_work)
- Naming Labels (redteam_dangerous_requests_expansion_work)
- Coverage Labels (redteam_dangerous_requests_expansion_work)
- Gap Labels (redteam_dangerous_requests_expansion_work)
- Evidence Labels (redteam_dangerous_requests_expansion_work)
- Review Labels (redteam_dangerous_requests_expansion_admin)
- Priority Labels (redteam_dangerous_requests_expansion_admin)
- Test Labels (redteam_dangerous_requests_expansion_admin)
- Language Labels (redteam_dangerous_requests_expansion_admin)
- Accessibility Labels (redteam_dangerous_requests_expansion_admin)
- Feedback Labels (redteam_dangerous_requests_expansion_admin)
