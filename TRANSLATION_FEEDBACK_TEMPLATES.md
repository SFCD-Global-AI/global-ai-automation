# Translation feedback templates (plan/simulation)

Grand queue increment 301, v3.1990.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `translation_feedback_templates_work` and `translation_feedback_templates_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_review, publish_speaker_recording, use_for_medical_or_legal_decision, overwrite_approved_phrase_alone.

Never: claim native review, publish speaker recording, use for medical or legal decision, overwrite approved phrase alone, buy/sell/pay/send/delete.

CLI: `automation-toolkit translation-feedback-templates`. Example: `examples/translation_feedback_templates_demo.py`.

Scenarios:
- Language labels (translation_feedback_templates_work)
- Phrase labels (translation_feedback_templates_work)
- Context labels (translation_feedback_templates_work)
- Dialect labels (translation_feedback_templates_work)
- Pronunciation labels (translation_feedback_templates_work)
- Reviewer Consent labels (translation_feedback_templates_work)
- Severity labels (translation_feedback_templates_admin)
- Suggestion labels (translation_feedback_templates_admin)
- Accessibility labels (translation_feedback_templates_admin)
- Dispute labels (translation_feedback_templates_admin)
- Approval labels (translation_feedback_templates_admin)
- Registry labels (translation_feedback_templates_admin)
