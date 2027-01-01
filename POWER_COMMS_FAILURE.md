# Power and communication failure simulation (plan/simulation)

Grand queue increment 117, v3.1806.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `power_failure` and `comms_failure` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: operate_generator_indoors, repair_live_electrics, command_medical_device, enter_flooded_electrical_area.

Never: operate generators indoors, repair live electrics, command medical devices, enter flooded electrical areas, buy/sell/pay/send/delete.

CLI: `automation-toolkit power-comms-failure`. Example: `examples/power_comms_failure_demo.py`.

Scenarios:
- Blackout Checklist Labels (power_failure)
- Battery Priority Labels (power_failure)
- Fridge Safety Labels (power_failure)
- Lighting Labels (power_failure)
- Medical Device Alert Labels (power_failure)
- Generator Warning Labels (power_failure)
- Offline Contact Labels (comms_failure)
- Message Queue Labels (comms_failure)
- Radio Check Labels (comms_failure)
- Meeting Point Labels (comms_failure)
- Restoration Check Labels (comms_failure)
- Failure Feedback Labels (comms_failure)
