# Release signing and badge freshness

Refinement increment 69, v3.1758.0. Plan/simulation only, experimental; nothing real has run this.

Release signing (HMAC integrity with transient key, never stored, certifies nothing) and offline badge/PyPI freshness checklists; signing and badge freshness strictly apart, live status only when actually checked. Domains **release_signing** and **badge_freshness** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `manifest_draft` (release_signing): Release manifest draft. First human action: maintainer declares files.
- `hash_labels` (release_signing): Hash labels checklist. First human action: maintainer declares hashes.
- `sign_manifest` (release_signing): Sign manifest draft. First human action: maintainer holds transient key.
- `verify_manifest` (release_signing): Verify manifest draft. First human action: maintainer checks signature.
- `badge_inventory` (badge_freshness): Badge inventory labels. First human action: maintainer declares badges.
- `badge_freshness` (badge_freshness): Badge freshness checklist. First human action: maintainer checks live pages.
- `pypi_alignment` (badge_freshness): PyPI alignment checklist. First human action: maintainer checks PyPI page.
- `release_notes_check` (badge_freshness): Release notes checklist. First human action: maintainer approves notes.

## Never
- store signing keys/secrets
- claim certification from a signature
- publish releases automatically
- fake badge/PyPI status
- buy/sell/pay/send/delete

CLI: `automation-toolkit release-signing-badges` · Module: `automation_release_signing_badges.py` · Example: `examples/release_signing_badges_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
