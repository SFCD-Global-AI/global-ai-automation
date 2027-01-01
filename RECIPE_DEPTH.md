# Recipe depth audit and deepening

Refinement increment 67, v3.1756.0. Plan/simulation only, experimental; nothing real has run this.

Recipe depth: audit field completeness/safety/tests/language labels and draft deeper steps/examples/edge cases/checklists; audit and deepening strictly apart, never auto-publish or claim real-world proven. Domains **depth_audit** and **deepening_draft** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `field_completeness` (depth_audit): Recipe field completeness audit. First human action: maintainer declares recipes.
- `safety_field_audit` (depth_audit): Safety field audit. First human action: maintainer reviews red tasks.
- `test_coverage_audit` (depth_audit): Test coverage labels audit. First human action: maintainer declares tests.
- `language_label_audit` (depth_audit): Language label audit. First human action: maintainer declares labels.
- `deepen_steps` (deepening_draft): Deepen steps draft. First human action: maintainer approves draft.
- `deepen_examples` (deepening_draft): Deepen examples draft. First human action: maintainer approves draft.
- `deepen_edge_cases` (deepening_draft): Deepen edge-case draft. First human action: maintainer approves draft.
- `deepen_checklist` (deepening_draft): Deepen checklist draft. First human action: maintainer approves draft.

## Never
- auto-publish recipes
- remove safety limits
- claim real-world proven without documented test
- execute recipes
- buy/sell/pay/send/delete

CLI: `automation-toolkit recipe-depth` · Module: `automation_recipe_depth.py` · Example: `examples/recipe_depth_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
