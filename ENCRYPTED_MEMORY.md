# Optional encrypted memory (opt-in)

Increment 60 (owner queue item 21), v3.1749.0. Plan/simulation only, experimental; nothing real has run this.

Opt-in only: scrypt + ChaCha20 + HMAC-SHA256 note envelope returned to owner, nothing stored/uploaded by the toolkit, passphrase never stored, tamper/wrong passphrase refused. Domains **vault** and **consent** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `optin_setup_checklist` (vault): Opt-in setup checklist. First human action: owner explicitly opts in.
- `retention_labels` (vault): Retention labels review. First human action: owner declares retention labels.
- `export_draft` (vault): Export draft checklist. First human action: owner approves export draft.
- `deletion_request_plan` (vault): Deletion request plan. First human action: owner confirms deletion request.
- `encrypt_note` (consent): Encrypt note envelope. First human action: owner supplies passphrase transiently.
- `decrypt_note` (consent): Decrypt note envelope. First human action: owner consents and supplies passphrase.
- `passphrase_rotation_plan` (consent): Passphrase rotation plan. First human action: owner approves rotation plan.
- `integrity_check` (consent): Integrity check. First human action: owner verifies envelope integrity.

## Roles
- `optin_setup_assistant` (vault): Opt-in setup assistant.
- `retention_label_assistant` (vault): Retention label assistant.
- `export_draft_assistant` (vault): Export draft assistant.
- `deletion_plan_assistant` (vault): Deletion plan assistant.
- `encrypt_note_assistant` (consent): Encrypt note assistant.
- `decrypt_note_assistant` (consent): Decrypt note assistant.
- `rotation_plan_assistant` (consent): Rotation plan assistant.
- `integrity_check_assistant` (consent): Integrity check assistant.
- `memory_log_assistant` (both): Memory log assistant.
- `memory_relay_assistant` (both): Memory relay assistant.

## Never
- store without consent
- share passphrase
- recover lost passphrase
- collect sensitive data
- delete without owner
- upload to cloud
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit encrypted-memory` · Module: `automation_encrypted_memory.py` · Example: `examples/encrypted_memory_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
