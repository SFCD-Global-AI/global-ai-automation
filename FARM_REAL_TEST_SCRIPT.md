# Farm real-test script with evidence form (plan/simulation)

Grand queue increment 124, v3.1813.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `farm_script` and `farm_evidence` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: spray_chemicals, dose_fertilizer, diagnose_plant_disease, treat_animals.

Never: spray chemicals, dose fertilizer, diagnose plant disease, treat animals, buy/sell/pay/send/delete.

CLI: `automation-toolkit farm-real-test-script`. Example: `examples/farm_real_test_script_demo.py`.

Scenarios:
- Field Task Labels (farm_script)
- Water Task Labels (farm_script)
- Seedling Task Labels (farm_script)
- Harvest Count Labels (farm_script)
- Tool Check Labels (farm_script)
- Weather Check Labels (farm_script)
- Photo Evidence Labels (farm_evidence)
- Video Evidence Labels (farm_evidence)
- Timing Labels (farm_evidence)
- Farmer Feedback Labels (farm_evidence)
- Animal Safety Labels (farm_evidence)
- Return Form Labels (farm_evidence)
