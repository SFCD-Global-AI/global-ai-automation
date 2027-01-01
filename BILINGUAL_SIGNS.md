# Bilingual signs (plan/simulation)

Grand queue increment 121, v3.1810.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `sign_draft` and `sign_review` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, block_exit_signage, remove_safety_sign, install_sign_without_permission.

Never: claim native review without review, block exit signage, remove safety signs, install without permission, buy/sell/pay/send/delete.

CLI: `automation-toolkit bilingual-signs`. Example: `examples/bilingual_signs_demo.py`.

Scenarios:
- Entrance Sign Labels (sign_draft)
- Exit Sign Labels (sign_draft)
- Toilet Sign Labels (sign_draft)
- Help Point Labels (sign_draft)
- Queue Sign Labels (sign_draft)
- Quiet Zone Labels (sign_draft)
- No-Photo Labels (sign_review)
- Accessibility Sign Labels (sign_review)
- Translation Check Labels (sign_review)
- Pictogram Labels (sign_review)
- Placement Labels (sign_review)
- Sign Feedback Labels (sign_review)
