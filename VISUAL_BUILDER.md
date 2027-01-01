# Visual builder (drag blocks)

Increment 59 (owner queue item 20), v3.1748.0. Plan/simulation only, experimental; nothing real has run this.

Drag-block flow drafts are graph-validated (allowlisted blocks, approval stop required, cycles refused) and rendered as standalone offline HTML; nothing executes. Domains **canvas** and **validation** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `block_palette` (canvas): Block palette labels. First human action: owner chooses block labels.
- `flow_draft` (canvas): Flow draft blocks. First human action: owner arranges draft blocks.
- `accessibility_labels` (canvas): Accessibility labels review. First human action: owner checks labels.
- `template_draft` (canvas): Template draft labels. First human action: owner approves template labels.
- `graph_validation` (validation): Graph validation. First human action: reviewer checks validation result.
- `simulation_preview` (validation): Simulation preview. First human action: owner approves preview.
- `export_json_draft` (validation): Export JSON draft. First human action: owner reviews exported draft.
- `undo_history_labels` (validation): Undo history labels. First human action: owner reviews history labels.

## Roles
- `palette_assistant` (canvas): Palette assistant.
- `flow_draft_assistant` (canvas): Flow draft assistant.
- `accessibility_label_assistant` (canvas): Accessibility label assistant.
- `template_assistant` (canvas): Template assistant.
- `graph_validation_assistant` (validation): Graph validation assistant.
- `simulation_preview_assistant` (validation): Simulation preview assistant.
- `export_draft_assistant` (validation): Export draft assistant.
- `undo_history_assistant` (validation): Undo history assistant.
- `builder_log_assistant` (both): Builder log assistant.
- `builder_relay_assistant` (both): Builder relay assistant.

## Never
- execute visual flows
- publish flows
- send/pay/delete actions
- bypass approval stop
- embed secrets
- run custom code
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit visual-builder` · Module: `automation_visual_builder.py` · Example: `examples/visual_builder_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
