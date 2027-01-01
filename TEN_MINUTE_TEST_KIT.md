# 10-minute test kit + feedback

Increment 62 (owner queue item 23), v3.1751.0. Plan/simulation only, experimental; nothing real has run this.

Guided 10-minute kit per audience with 3 anonymous feedback questions; no account, payment or personal data, nothing published/contacted without consent. Domains **guided_test** and **feedback** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `choose_task` (guided_test): Choose your task. First human action: tester chooses audience task.
- `timer_plan` (guided_test): 10-minute timer plan. First human action: tester approves timer plan.
- `accessibility_setup` (guided_test): Accessibility setup checklist. First human action: tester chooses reading settings.
- `result_capture_labels` (guided_test): Result capture labels. First human action: tester declares result labels.
- `feedback_triage` (feedback): Feedback triage labels. First human action: maintainer reviews feedback labels.
- `anonymize_labels` (feedback): Anonymize feedback labels. First human action: maintainer checks anonymous labels.
- `followup_draft` (feedback): Follow-up draft labels. First human action: maintainer approves draft.
- `scoreboard_draft` (feedback): Scoreboard draft labels. First human action: maintainer reviews scoreboard draft.

## Roles
- `choose_task_assistant` (guided_test): Choose task assistant.
- `timer_plan_assistant` (guided_test): Timer plan assistant.
- `accessibility_setup_assistant` (guided_test): Accessibility setup assistant.
- `result_capture_assistant` (guided_test): Result capture assistant.
- `feedback_triage_assistant` (feedback): Feedback triage assistant.
- `anonymize_assistant` (feedback): Anonymize assistant.
- `followup_draft_assistant` (feedback): Follow-up draft assistant.
- `scoreboard_draft_assistant` (feedback): Scoreboard draft assistant.
- `testkit_log_assistant` (both): Test kit log assistant.
- `testkit_relay_assistant` (both): Test kit relay assistant.

## Never
- collect personal data
- publish feedback without consent
- promise rewards
- contact testers without consent
- alter test results
- require account/payment
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit ten-minute-test-kit` · Module: `automation_ten_minute_test_kit.py` · Example: `examples/ten_minute_test_kit_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
