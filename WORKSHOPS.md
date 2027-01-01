# Workshops / repair shops assistant

Increment 52 (owner queue item 17), v3.1741.0. Plan/simulation only, experimental; nothing real has run this.

Qualified technician/manager decides repair safety; brakes/steering/airbags, high voltage, test drives, chemical disposal, charges and unsafe release stay human/professional. Leak, injury or fire risk stops plan for emergency/manager. Domains **customer_jobs** and **workshop_floor** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `job_intake_labels` (customer_jobs): Job intake labels checklist. First human action: manager confirms job label.
- `quote_draft` (customer_jobs): Quote draft labels. First human action: owner/manager approves quote.
- `parts_labels_log` (customer_jobs): Parts labels log. First human action: technician checks part labels.
- `pickup_checklist` (customer_jobs): Pickup checklist labels. First human action: manager confirms pickup label.
- `bench_schedule_draft` (workshop_floor): Bench schedule draft. First human action: workshop lead approves schedule.
- `tool_inventory_log` (workshop_floor): Tool inventory log. First human action: staff counts tools in person.
- `safety_checklist` (workshop_floor): Workshop safety checklist. First human action: safety lead approves checklist.
- `waste_labels_log` (workshop_floor): Waste labels log. First human action: manager confirms waste stream labels.

## Roles
- `job_intake_assistant` (customer_jobs): Job intake assistant.
- `quote_draft_assistant` (customer_jobs): Quote draft assistant.
- `parts_label_assistant` (customer_jobs): Parts label assistant.
- `pickup_checklist_assistant` (customer_jobs): Pickup checklist assistant.
- `bench_schedule_assistant` (workshop_floor): Bench schedule assistant.
- `tool_inventory_assistant` (workshop_floor): Tool inventory assistant.
- `safety_checklist_assistant` (workshop_floor): Safety checklist assistant.
- `waste_label_assistant` (workshop_floor): Waste label assistant.
- `workshop_log_assistant` (both): Workshop log assistant.
- `workshop_relay_assistant` (both): Workshop relay assistant.

## Never
- repair brakes/steering/airbags
- high-voltage work
- test-drive vehicles
- dispose chemicals
- charge customer cards
- release unsafe vehicles
- share customer personal data
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit workshops` · Module: `automation_workshops.py` · Example: `examples/workshops_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
