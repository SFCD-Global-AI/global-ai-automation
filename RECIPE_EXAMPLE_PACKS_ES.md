# Recipe example packs ES (plan/simulation)

Grand queue increment 174, v3.1863.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `example_packs_es` and `pack_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, auto_publish_pack, publish_personal_data, remove_safety_stop.

Never: claim native reviewed without review, auto publish pack, publish personal data, remove safety stop, buy/sell/pay/send/delete.

CLI: `automation-toolkit recipe-example-packs-es`. Example: `examples/recipe_example_packs_es_demo.py`.

Scenarios:
- Example Labels (example_packs_es)
- Translation Labels (example_packs_es)
- Glossary Labels (example_packs_es)
- Pronunciation Labels (example_packs_es)
- Accessibility Labels (example_packs_es)
- Evidence Labels (example_packs_es)
- Review Labels (pack_admin)
- Consent Labels (pack_admin)
- Privacy Labels (pack_admin)
- Version Labels (pack_admin)
- Feedback Labels (pack_admin)
- Archive Labels (pack_admin)
