# Pets care assistant

Increment 45 (owner queue item 10), v3.1734.0. Plan/simulation only, experimental; nothing real has run this.

Daily care reminders and vet-visit preparation kept strictly apart; named owner and veterinarian decide health. Domains `daily_care` and `vet_preparation` are kept strictly apart (tested).

## Scenarios
- Feeding routine reminder (owner amounts) (`feeding_routine_reminder`, daily_care) — first human action: owner confirms food/amounts from vet guidance.
- Walk routine plan (mapped route labels) (`walk_routine_plan`, daily_care) — first human action: owner confirms route, leash and weather.
- Play/enrichment plan (`play_enrichment_plan`, daily_care) — first human action: owner confirms safe toys labels.
- Grooming reminder (gentle, stop if stressed) (`grooming_reminder`, daily_care) — first human action: owner confirms grooming needs.
- Vet visit preparation checklist (`vet_visit_preparation`, vet_preparation) — first human action: owner confirms appointment label.
- Vaccination reminder (official record) (`vaccination_reminder`, vet_preparation) — first human action: owner confirms record with veterinarian.
- Symptom observation log (labels for vet) (`symptom_observation_log`, vet_preparation) — first human action: owner records only what was seen.
- Travel with pet checklist (`travel_pet_checklist`, vet_preparation) — first human action: owner confirms carrier/documents labels.

## Roles
- Feeding reminder assistant (`feeding_reminder`, daily_care)
- Walk planner assistant (`walk_planner`, daily_care)
- Play planner assistant (`play_planner`, daily_care)
- Grooming reminder assistant (`grooming_reminder`, daily_care)
- Vet visit preparation assistant (`vet_visit_assistant`, vet_preparation)
- Vaccination reminder assistant (`vaccine_reminder`, vet_preparation)
- Observation log assistant (`observation_log_assistant`, vet_preparation)
- Travel checklist assistant (`travel_checklist_assistant`, vet_preparation)
- Pet log assistant (`pet_log_assistant`, both)
- Pet relay assistant (`pet_relay_assistant`, both)

## Never / red (named responsible person only)
- diagnose/treat pet
- administer medication
- decide food/dose
- punish/restrain pet
- leave pet in hot car
- breed/sell pet
- mix daily care and vet preparation domains
- record/track people
- buy/sell/pay/send/delete

CLI: `automation-toolkit pets-care` · Module: `automation_pets_care.py` · Example: `examples/pets_care_demo.py`
