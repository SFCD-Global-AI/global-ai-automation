# Emergency phrases by country (plan/simulation)

Grand queue increment 120, v3.1809.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `phrase_pack` and `country_review` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: claim_native_reviewed_without_review, replace_emergency_call, invent_official_number, give_medical_diagnosis.

Never: claim native review without review, replace emergency calls, invent official numbers, diagnose, buy/sell/pay/send/delete.

CLI: `automation-toolkit emergency-phrases-country`. Example: `examples/emergency_phrases_country_demo.py`.

Scenarios:
- Help Phrase Labels (phrase_pack)
- Ambulance Phrase Labels (phrase_pack)
- Fire Phrase Labels (phrase_pack)
- Police Phrase Labels (phrase_pack)
- Address Phrase Labels (phrase_pack)
- Allergy Phrase Labels (phrase_pack)
- Child Lost Labels (country_review)
- Safe Place Labels (country_review)
- Official Number Labels (country_review)
- Local Language Check (country_review)
- Pronunciation Labels (country_review)
- Phrase Feedback Labels (country_review)
