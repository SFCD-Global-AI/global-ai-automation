# Signable conformance report + SBOM

Increment 58 (owner queue item 19), v3.1747.0. Plan/simulation only, experimental; nothing real has run this.

Canonical report can be HMAC-signed/verified with a transient key (integrity only, certifies nothing); CycloneDX-like SBOM is built from declared components/hashes. Domains **report** and **sbom** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `evidence_checklist` (report): Conformance evidence checklist. First human action: reviewer declares evidence labels.
- `signer_review` (report): Signer review checklist. First human action: named signer reviews report.
- `exception_log` (report): Exception log labels. First human action: reviewer declares exceptions.
- `release_verification` (report): Release verification checklist. First human action: maintainer declares release labels.
- `component_inventory` (sbom): Component inventory labels. First human action: maintainer declares components.
- `license_labels_review` (sbom): License labels review. First human action: reviewer checks license labels.
- `hash_manifest` (sbom): Hash manifest labels. First human action: maintainer declares hashes.
- `vulnerability_label_review` (sbom): Vulnerability label review. First human action: security reviewer declares labels.

## Roles
- `evidence_assistant` (report): Evidence assistant.
- `signer_review_assistant` (report): Signer review assistant.
- `exception_log_assistant` (report): Exception log assistant.
- `release_verify_assistant` (report): Release verification assistant.
- `component_inventory_assistant` (sbom): Component inventory assistant.
- `license_review_assistant` (sbom): License review assistant.
- `hash_manifest_assistant` (sbom): Hash manifest assistant.
- `vulnerability_label_assistant` (sbom): Vulnerability label assistant.
- `conformance_log_assistant` (both): Conformance log assistant.
- `conformance_relay_assistant` (both): Conformance relay assistant.

## Never
- certify compliance
- sign for another person
- publish releases
- claim compliance
- hide vulnerabilities
- use/store private keys
- alter evidence
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit conformance-sbom` · Module: `automation_conformance_sbom.py` · Example: `examples/conformance_sbom_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
