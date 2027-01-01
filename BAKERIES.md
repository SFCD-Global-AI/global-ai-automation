# Bakeries assistant

Increment 49 (owner queue item 14), v3.1738.0. Plan/simulation only, experimental; nothing real has run this.

Baker/manager decides allergens and food safety; expired ingredients, oven/gas repair, unattended oven, payments and customer data stay human/professional. Smoke or allergic reaction stops plan for emergency services. Domains **production** and **counter** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `dough_schedule_draft` (production): Dough schedule draft. First human action: baker approves schedule.
- `proofing_log_declared` (production): Declared proofing log. First human action: baker checks dough in person.
- `oven_batch_labels` (production): Oven batch labels. First human action: baker confirms batch labels.
- `ingredient_stock_log` (production): Ingredient stock log. First human action: baker checks stock labels.
- `display_allergen_labels` (counter): Display allergen labels review. First human action: named baker/manager confirms allergens.
- `preorder_labels` (counter): Preorder labels checklist. First human action: manager confirms preorder labels.
- `waste_log` (counter): Waste log labels. First human action: manager reviews waste labels.
- `counter_cleaning_schedule` (counter): Counter cleaning schedule. First human action: manager approves schedule.

## Roles
- `dough_schedule_assistant` (production): Dough schedule assistant.
- `proofing_log_assistant` (production): Proofing log assistant.
- `oven_batch_assistant` (production): Oven batch assistant.
- `ingredient_stock_assistant` (production): Ingredient stock assistant.
- `display_label_assistant` (counter): Display label assistant.
- `preorder_assistant` (counter): Preorder assistant.
- `waste_log_assistant` (counter): Waste log assistant.
- `counter_cleaning_assistant` (counter): Counter cleaning assistant.
- `bakery_log_assistant` (both): Bakery log assistant.
- `bakery_relay_assistant` (both): Bakery relay assistant.

## Never
- decide allergen safety
- use expired ingredients
- repair oven/gas/electrical
- operate oven unattended
- pay suppliers
- collect customer personal data
- change food-safety limits
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit bakeries` · Module: `automation_bakeries.py` · Example: `examples/bakeries_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
