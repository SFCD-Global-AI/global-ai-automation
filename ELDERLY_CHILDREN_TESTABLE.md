# Elderly and children testable categories

Refinement increment 66, v3.1755.0. Plan/simulation only, experimental; nothing real has run this.

Testable elderly and children categories with consent: routines, check-ins, walk/video-call and reading/play-learning drafts; elderly support and children support strictly apart, never lifting/medicating/supervising alone/tracking. Domains **elderly_support** and **children_support** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `elderly_routine` (elderly_support): Elderly daily routine draft. First human action: older person consents.
- `elderly_check_in` (elderly_support): Elderly check-in labels. First human action: family/caregiver named.
- `elderly_walk_companion` (elderly_support): Walk companion plan. First human action: caregiver approves route.
- `elderly_video_call` (elderly_support): Family video-call checklist. First human action: older person consents.
- `child_routine` (children_support): Child routine checklist. First human action: parent/guardian approves.
- `child_reading` (children_support): Child reading time plan. First human action: parent/guardian present.
- `child_play_learning` (children_support): Play-learning draft. First human action: parent/guardian present.
- `child_safety_checklist` (children_support): Child safety checklist. First human action: parent/guardian checks.

## Never
- lift/restrain people
- medicate
- supervise children alone
- track/record people
- collect child/elderly personal data
- buy/sell/pay/send/delete

CLI: `automation-toolkit elderly-children-testable` · Module: `automation_elderly_children_testable.py` · Example: `examples/elderly_children_testable_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
