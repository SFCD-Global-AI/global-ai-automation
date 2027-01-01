# Local transport testable categories

Refinement increment 77, v3.1766.0. Plan/simulation only, experimental; nothing real has run this.

Accessible trip/official timetable/fare/school-route planning and vehicle/bicycle/cargo/maintenance readiness; trip planning and vehicle readiness strictly apart, never driving/repairing/deciding safety. Domains **trip_planning** and **vehicle_readiness** stay strictly apart (tested). A named responsible person approves and owns every decision; red tasks are professional/owner-only and are never assigned to a helper.

## Scenarios
- `accessible_trip` (trip_planning): Accessible trip plan draft. First human action: traveler declares access needs.
- `official_timetable` (trip_planning): Official timetable read-back. First human action: official source named.
- `fare_label_check` (trip_planning): Fare label checklist. First human action: official fare source named.
- `school_route_labels` (trip_planning): School route label draft. First human action: responsible adult named.
- `pre_trip_checklist` (vehicle_readiness): Vehicle pre-trip checklist. First human action: licensed driver named.
- `bicycle_checklist` (vehicle_readiness): Bicycle readiness checklist. First human action: owner declares bicycle label.
- `cargo_labels` (vehicle_readiness): Cargo label draft. First human action: driver declares load labels.
- `maintenance_reminder` (vehicle_readiness): Maintenance reminder draft. First human action: owner declares service labels.

## Never
- drive vehicles
- repair brakes/steering/airbags
- decide route safety
- transport children alone
- buy/sell/pay/send/delete

CLI: `automation-toolkit local-transport-testable` · Module: `automation_local_transport_testable.py` · Example: `examples/local_transport_testable_demo.py`

## Em português simples

É plano, checklist e simulação: nada executa, envia, compra, paga, apaga ou comanda aparelho/robô de verdade. A pessoa responsável nomeada decide; tarefa vermelha é só do profissional/dono.
