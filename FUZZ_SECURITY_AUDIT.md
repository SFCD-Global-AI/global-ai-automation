# Fuzzing and security audit for all robot systems

Refinement increment 70, v3.1759.0. Plan/simulation only, experimental; nothing real has run this.

Deterministic seeded fuzzing (label mutation, dangerous-request and secret refusal, domain mixing) plus permission/network/dependency audit checklists for every robot system; fuzz and audit strictly apart, simulation only. Domains **fuzz_campaign** and **security_audit** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `label_mutation_fuzz` (fuzz_campaign): Label mutation fuzz plan. First human action: maintainer sets seed.
- `dangerous_request_fuzz` (fuzz_campaign): Dangerous request refusal fuzz. First human action: maintainer sets seed.
- `secret_leak_fuzz` (fuzz_campaign): Secret leak refusal fuzz. First human action: maintainer sets seed.
- `domain_mix_fuzz` (fuzz_campaign): Domain mixing fuzz plan. First human action: maintainer sets seed.
- `permission_audit` (security_audit): Permission audit checklist. First human action: maintainer declares switches.
- `network_audit` (security_audit): Network audit checklist. First human action: maintainer declares endpoints.
- `dependency_audit` (security_audit): Dependency audit labels. First human action: maintainer declares components.
- `report_draft` (security_audit): Audit report draft. First human action: maintainer reviews report.

## Never
- exploit real systems
- bypass safety limits
- publish unfixed vulnerabilities
- command real robots
- collect secrets
- buy/sell/pay/send/delete

CLI: `automation-toolkit fuzz-security-audit` · Module: `automation_fuzz_security_audit.py` · Example: `examples/fuzz_security_audit_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
