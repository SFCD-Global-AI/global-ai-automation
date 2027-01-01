# Clickable visual simulation of robot systems

Increment 63 (owner queue item 24), v3.1752.0. Plan/simulation only, experimental; nothing real has run this.

Clickable offline simulation cards for every robot system (construction, beach lifesaving, firefighter, hospital, eldercare, farm, ocean cleanup, sewer/drain, exploration, teaching/library, classroom teacher, delivery/logistics, infrastructure inspection, reforestation) with green/yellow/red explanations; no real robot commanded. Domains **robot_catalog** and **simulation** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `construction_simulation` (robot_catalog): Construction simulation card. First human action: responsible person chooses card.
- `rescue_simulation` (robot_catalog): Rescue simulation card. First human action: responsible person chooses card.
- `care_simulation` (robot_catalog): Care simulation card. First human action: responsible person chooses card.
- `environment_simulation` (robot_catalog): Environment simulation card. First human action: responsible person chooses card.
- `teaching_delivery_simulation` (simulation): Teaching/delivery simulation card. First human action: responsible person chooses card.
- `inspection_reforestation_simulation` (simulation): Inspection/reforestation simulation card. First human action: responsible person chooses card.
- `safety_gate_simulation` (simulation): Safety gate simulation. First human action: responsible person reviews gate.
- `feedback_labels` (simulation): Simulation feedback labels. First human action: tester declares feedback labels.

## Roles
- `catalog_card_assistant` (robot_catalog): Catalog card assistant.
- `rescue_card_assistant` (robot_catalog): Rescue card assistant.
- `care_card_assistant` (robot_catalog): Care card assistant.
- `environment_card_assistant` (robot_catalog): Environment card assistant.
- `teaching_delivery_card_assistant` (simulation): Teaching/delivery card assistant.
- `inspection_card_assistant` (simulation): Inspection card assistant.
- `safety_gate_assistant` (simulation): Safety gate assistant.
- `simulation_feedback_assistant` (simulation): Simulation feedback assistant.
- `simulation_log_assistant` (both): Simulation log assistant.
- `simulation_relay_assistant` (both): Simulation relay assistant.

## Never
- command real robots
- claim simulation was real-world test
- bypass professional
- locate people without legal basis
- publish results without review
- collect personal data
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit robot-visual-simulation` · Module: `automation_robot_visual_simulation.py` · Example: `examples/robot_visual_simulation_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
