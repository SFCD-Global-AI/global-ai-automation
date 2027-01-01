# Home energy testable categories

Refinement increment 78, v3.1767.0. Plan/simulation only, experimental; nothing real has run this.

Appliance schedule/shade/standby/solar-question saving plans and meter/bill/outage/battery records; saving and records strictly apart, never electrical/gas repair/install/disconnect/contract. Domains **energy_saving** and **energy_records** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `appliance_schedule` (energy_saving): Appliance schedule draft. First human action: owner declares appliance labels.
- `shade_ventilation` (energy_saving): Shade and ventilation checklist. First human action: owner declares room labels.
- `standby_labels` (energy_saving): Standby label checklist. First human action: owner declares device labels.
- `solar_readiness` (energy_saving): Solar readiness question draft. First human action: owner names qualified installer.
- `meter_reading_log` (energy_records): Meter reading log draft. First human action: owner declares readings.
- `bill_label_check` (energy_records): Bill label checklist. First human action: owner declares bill labels.
- `outage_log` (energy_records): Outage observation log. First human action: owner declares outage labels.
- `battery_labels` (energy_records): Battery label checklist. First human action: owner declares battery labels.

## Never
- repair electrical/gas systems
- install solar/batteries
- disconnect supply
- sign tariff contracts
- buy/sell/pay/send/delete

CLI: `automation-toolkit home-energy-testable` · Module: `automation_home_energy_testable.py` · Example: `examples/home_energy_testable_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
