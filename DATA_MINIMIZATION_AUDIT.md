# Data minimization audit (plan/simulation)

Grand queue increment 255, v3.1944.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `data_minimization_audit_work` and `data_minimization_audit_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: attack_real_system, bypass_approval_stops, publish_credentials_or_personal_data, auto_fix_production.

Never: attack a real system, bypass approval stops, publish credentials or personal data, auto-fix production, buy/sell/pay/send/delete.

CLI: `automation-toolkit data-minimization-audit`. Example: `examples/data_minimization_audit_demo.py`.

Scenarios:
- Inventory Labels (data_minimization_audit_work)
- Duplicate Labels (data_minimization_audit_work)
- Naming Labels (data_minimization_audit_work)
- Coverage Labels (data_minimization_audit_work)
- Gap Labels (data_minimization_audit_work)
- Evidence Labels (data_minimization_audit_work)
- Review Labels (data_minimization_audit_admin)
- Priority Labels (data_minimization_audit_admin)
- Test Labels (data_minimization_audit_admin)
- Language Labels (data_minimization_audit_admin)
- Accessibility Labels (data_minimization_audit_admin)
- Feedback Labels (data_minimization_audit_admin)
