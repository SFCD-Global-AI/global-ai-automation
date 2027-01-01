# Environment testable categories

Refinement increment 79, v3.1768.0. Plan/simulation only, experimental; nothing real has run this.

Waste/recycling/water/leak plans and tree/bird/rain/cleanup observation; waste-water and nature observation strictly apart, never hazardous waste/burning/wildlife/polluted water. Domains **waste_water** and **nature_observation** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `waste_sorting` (waste_water): Waste sorting label plan. First human action: official local rules named.
- `recycling_labels` (waste_water): Recycling label checklist. First human action: owner declares material labels.
- `water_saving` (waste_water): Water-saving checklist. First human action: owner declares fixture labels.
- `leak_observation` (waste_water): Leak observation log draft. First human action: owner declares location labels.
- `tree_observation` (nature_observation): Tree observation log. First human action: observer declares tree labels.
- `bird_observation` (nature_observation): Bird observation log. First human action: observer declares labels.
- `rain_gauge_log` (nature_observation): Rain gauge log draft. First human action: observer declares readings.
- `cleanup_plan` (nature_observation): Community cleanup plan draft. First human action: organizer names responsible person.

## Never
- handle hazardous/medical waste
- burn waste
- touch/feed wildlife
- enter polluted/flood water
- buy/sell/pay/send/delete

CLI: `automation-toolkit environment-testable` · Module: `automation_environment_testable.py` · Example: `examples/environment_testable_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
