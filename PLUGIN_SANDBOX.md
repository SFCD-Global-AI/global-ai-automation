# Plugin sandbox

Increment 61 (owner queue item 22), v3.1750.0. Plan/simulation only, experimental; nothing real has run this.

Declarative manifests only: allowlisted count/sum/label/flag operations simulated with quarantined output; plugin code is never imported/executed and no network/file/process permission is granted. Domains **manifest** and **runtime_simulation** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `manifest_review` (manifest): Plugin manifest review. First human action: reviewer declares manifest labels.
- `permission_labels` (manifest): Permission labels review. First human action: reviewer checks requested permissions.
- `resource_budget` (manifest): Resource budget labels. First human action: owner declares budget labels.
- `compatibility_labels` (manifest): Compatibility labels review. First human action: reviewer checks compatibility labels.
- `declarative_rule_simulation` (runtime_simulation): Declarative rule simulation. First human action: owner approves simulation.
- `input_validation` (runtime_simulation): Input validation labels. First human action: reviewer checks input labels.
- `output_quarantine` (runtime_simulation): Output quarantine review. First human action: owner reviews quarantined output.
- `audit_log_labels` (runtime_simulation): Audit log labels. First human action: reviewer checks audit labels.

## Roles
- `manifest_review_assistant` (manifest): Manifest review assistant.
- `permission_label_assistant` (manifest): Permission label assistant.
- `resource_budget_assistant` (manifest): Resource budget assistant.
- `compatibility_assistant` (manifest): Compatibility assistant.
- `rule_simulation_assistant` (runtime_simulation): Rule simulation assistant.
- `input_validation_assistant` (runtime_simulation): Input validation assistant.
- `output_quarantine_assistant` (runtime_simulation): Output quarantine assistant.
- `audit_log_assistant` (runtime_simulation): Audit log assistant.
- `sandbox_log_assistant` (both): Sandbox log assistant.
- `sandbox_relay_assistant` (both): Sandbox relay assistant.

## Never
- execute plugin code
- import plugin modules
- grant network/file/process access
- install/publish plugins
- bypass approval
- run shell commands
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit plugin-sandbox` · Module: `automation_plugin_sandbox.py` · Example: `examples/plugin_sandbox_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
