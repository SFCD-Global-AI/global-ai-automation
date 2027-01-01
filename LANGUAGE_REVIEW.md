# Native language review queue

Refinement increment 68, v3.1757.0. Plan/simulation only, experimental; nothing real has run this.

Native language review queue with honest counts (reviewed only when documented), priority by declared speakers, phrase/sign-language packets; queue and packet strictly apart, never claim native-reviewed without review. Domains **review_queue** and **review_packet** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `priority_queue` (review_queue): Review priority queue draft. First human action: maintainer declares languages.
- `speaker_invite_draft` (review_queue): Native speaker invite draft. First human action: maintainer approves invite.
- `phrase_packet` (review_queue): Phrase packet draft. First human action: maintainer declares phrases.
- `sign_language_packet` (review_queue): Sign language interpreter packet. First human action: qualified interpreter named.
- `review_checklist` (review_packet): Review checklist draft. First human action: reviewer consents.
- `correction_triage` (review_packet): Correction triage labels. First human action: maintainer reviews.
- `credit_labels` (review_packet): Reviewer credit labels. First human action: reviewer consents to credit.
- `release_notes_draft` (review_packet): Language release notes draft. First human action: maintainer approves.

## Never
- claim native-reviewed without documented review
- machine-translate sign languages
- publish reviewer personal data
- contact speakers without consent
- buy/sell/pay/send/delete

CLI: `automation-toolkit language-review` · Module: `automation_language_review.py` · Example: `examples/language_review_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
