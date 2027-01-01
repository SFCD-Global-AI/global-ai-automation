# Preventive health testable categories

Refinement increment 64, v3.1753.0. Plan/simulation only, experimental; nothing real has run this.

Testable preventive-health categories first: vaccination/screening reminders, activity/sleep routines, appointment prep and label read-back; prevention and follow-up strictly apart, never diagnosis/prescription/dose/triage. Domains **prevention** and **follow_up** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `vaccination_reminder` (prevention): Vaccination reminder labels. First human action: person confirms official record.
- `screening_reminder` (prevention): Screening reminder labels. First human action: person confirms eligibility with clinician.
- `activity_routine` (prevention): Activity routine draft. First human action: person chooses gentle activity.
- `sleep_routine` (prevention): Sleep routine draft. First human action: person chooses bedtime routine.
- `appointment_prep` (follow_up): Appointment preparation checklist. First human action: person confirms appointment.
- `medication_label_check` (follow_up): Medication label read-back. First human action: pharmacist/clinician confirms label.
- `symptom_diary_labels` (follow_up): Symptom diary labels for clinician. First human action: person declares labels only.
- `follow_up_reminder` (follow_up): Follow-up reminder draft. First human action: clinician sets follow-up.

## Never
- diagnose
- prescribe or change dose
- interpret medical test results
- decide emergency triage
- collect health records
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit preventive-health` · Module: `automation_preventive_health.py` · Example: `examples/preventive_health_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
