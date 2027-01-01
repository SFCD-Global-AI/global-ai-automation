# Demo and simulator for all systems

Refinement increment 71, v3.1760.0. Plan/simulation only, experimental; nothing real has run this.

Demo/simulator covering all systems (robots, everyday areas, base tools) with green/yellow/red and approval-stop cards, accessibility and offline checklists; catalog and simulator cards strictly apart. Domains **demo_catalog** and **simulator_cards** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `system_catalog` (demo_catalog): All-systems demo catalog. First human action: maintainer declares systems.
- `accessibility_check` (demo_catalog): Demo accessibility checklist. First human action: tester declares needs.
- `language_labels` (demo_catalog): Demo language labels. First human action: maintainer declares languages.
- `offline_check` (demo_catalog): Offline demo checklist. First human action: maintainer checks offline copy.
- `green_card` (simulator_cards): Green card draft. First human action: maintainer approves card.
- `yellow_card` (simulator_cards): Yellow card draft. First human action: maintainer approves card.
- `red_card` (simulator_cards): Red card draft. First human action: maintainer approves card.
- `approval_stop_card` (simulator_cards): Approval stop card draft. First human action: maintainer approves card.

## Never
- command real robots from demo
- collect tester personal data
- claim real-world proven
- publish automatically
- buy/sell/pay/send/delete

CLI: `automation-toolkit demo-simulator-all` · Module: `automation_demo_simulator_all.py` · Example: `examples/demo_simulator_all_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
