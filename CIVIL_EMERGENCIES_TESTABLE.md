# Civil emergencies testable categories

Refinement increment 74, v3.1763.0. Plan/simulation only, experimental; nothing real has run this.

Household kit/meeting/documents/pet readiness and official-alert/neighbor/cooling-point/seasonal community readiness; household and community strictly apart, never rescue/treatment/authority orders. Domains **household_readiness** and **community_readiness** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `emergency_kit` (household_readiness): Household emergency kit checklist. First human action: household names responsible adult.
- `family_meeting_plan` (household_readiness): Family meeting plan draft. First human action: family declares meeting labels.
- `documents_power` (household_readiness): Documents and power checklist. First human action: owner declares label categories.
- `pet_emergency_plan` (household_readiness): Pet emergency plan draft. First human action: owner declares pet needs.
- `official_alert_readback` (community_readiness): Official alert read-back checklist. First human action: official source named.
- `neighbor_checkin` (community_readiness): Consented neighbor check-in draft. First human action: neighbors consent.
- `cooling_supply_point` (community_readiness): Cooling and supply point checklist. First human action: official operator named.
- `seasonal_risk_review` (community_readiness): Seasonal risk review draft. First human action: community names responsible person.

## Never
- enter flood/fire/collapse
- diagnose/treat injuries
- impersonate authorities
- order evacuations
- buy/sell/pay/send/delete

CLI: `automation-toolkit civil-emergencies-testable` · Module: `automation_civil_emergencies_testable.py` · Example: `examples/civil_emergencies_testable_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
