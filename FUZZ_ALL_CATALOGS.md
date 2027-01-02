# Fuzz all catalogs (plan/simulation)

Grand queue increment 264, v3.1953.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `fuzz_all_catalogs_work` and `fuzz_all_catalogs_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: attack_real_system, bypass_approval_stops, publish_credentials_or_personal_data, auto_fix_production.

Never: attack real system, bypass approval stops, publish credentials or personal data, auto fix production, buy/sell/pay/send/delete.

CLI: `automation-toolkit fuzz-all-catalogs`. Example: `examples/fuzz_all_catalogs_demo.py`.

Scenarios:
- Catalog inventory labels (fuzz_all_catalogs_work)
- Field labels (fuzz_all_catalogs_work)
- Domain labels (fuzz_all_catalogs_work)
- Role labels (fuzz_all_catalogs_work)
- Refusal labels (fuzz_all_catalogs_work)
- Evidence labels (fuzz_all_catalogs_work)
- Review labels (fuzz_all_catalogs_admin)
- Priority labels (fuzz_all_catalogs_admin)
- Test labels (fuzz_all_catalogs_admin)
- Language labels (fuzz_all_catalogs_admin)
- Accessibility labels (fuzz_all_catalogs_admin)
- Feedback labels (fuzz_all_catalogs_admin)
