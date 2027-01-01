# Gyms assistant

Increment 51 (owner queue item 16), v3.1740.0. Plan/simulation only, experimental; nothing real has run this.

Qualified instructor/manager decides training and safety; medical advice, child supervision, equipment repair, charges, tracking and damaged equipment stay human/professional. Chest pain/collapse stops plan for emergency services. Domains **member_support** and **facility** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `class_schedule_draft` (member_support): Class schedule draft. First human action: manager/instructor approves schedule.
- `equipment_orientation_labels` (member_support): Equipment orientation labels. First human action: qualified instructor confirms labels.
- `attendance_labels_consent` (member_support): Attendance labels with consent. First human action: member consents to label.
- `accessibility_support_labels` (member_support): Accessibility support labels. First human action: member consents to labels shared.
- `equipment_visual_inspection` (facility): Equipment visual inspection log. First human action: trained staff inspects in person.
- `cleaning_schedule` (facility): Cleaning schedule checklist. First human action: manager approves schedule.
- `locker_area_checklist` (facility): Locker area checklist. First human action: staff checks area without opening lockers.
- `maintenance_report_draft` (facility): Maintenance report draft. First human action: manager reviews report.

## Roles
- `class_schedule_assistant` (member_support): Class schedule assistant.
- `orientation_label_assistant` (member_support): Orientation label assistant.
- `attendance_label_assistant` (member_support): Attendance label assistant.
- `accessibility_support_assistant` (member_support): Accessibility support assistant.
- `equipment_inspection_assistant` (facility): Equipment inspection assistant.
- `gym_cleaning_assistant` (facility): Gym cleaning assistant.
- `locker_checklist_assistant` (facility): Locker checklist assistant.
- `gym_maintenance_assistant` (facility): Gym maintenance assistant.
- `gym_log_assistant` (both): Gym log assistant.
- `gym_relay_assistant` (both): Gym relay assistant.

## Never
- prescribe training/medical advice
- supervise children alone
- repair equipment
- charge member cards
- record/track members
- use damaged equipment
- open member lockers
- buy/sell/pay/send/delete

CLI: `automation-toolkit gyms` · Module: `automation_gyms.py` · Example: `examples/gyms_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
