# Family farming testable categories

Refinement increment 75, v3.1764.0. Plan/simulation only, experimental; nothing real has run this.

Water rotation/harvest/seedling/shade-compost planning and soil/crop/tool/crate records; planning and records strictly apart, never chemicals/doses/diagnosis/animal treatment. Domains **crop_planning** and **farm_records** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `water_rotation` (crop_planning): Water rotation draft. First human action: farmer declares plots.
- `harvest_calendar` (crop_planning): Harvest calendar draft. First human action: farmer declares crop labels.
- `seedling_care` (crop_planning): Seedling care checklist. First human action: farmer declares seedling labels.
- `shade_compost` (crop_planning): Shade and compost checklist. First human action: farmer declares material labels.
- `soil_observation` (farm_records): Soil observation log draft. First human action: farmer declares readings.
- `crop_row_observation` (farm_records): Crop row observation log. First human action: farmer declares row labels.
- `tool_storage` (farm_records): Tool storage checklist. First human action: farmer declares tool labels.
- `market_crate_labels` (farm_records): Market crate label draft. First human action: farmer declares crate labels.

## Never
- spray pesticide/herbicide
- decide fertilizer dose
- diagnose crop/animal disease
- treat/slaughter animals
- buy/sell/pay/send/delete

CLI: `automation-toolkit family-farming-testable` · Module: `automation_family_farming_testable.py` · Example: `examples/family_farming_testable_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
