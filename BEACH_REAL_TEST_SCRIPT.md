# Beach real-test script with evidence form (plan/simulation)

Grand queue increment 126, v3.1815.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels.

Domains `beach_script` and `beach_evidence` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: enter_surf_rescue, defibrillate, treat_injury, enter_shark_area.

Never: enter surf rescue, defibrillate, treat injury, enter shark area, buy/sell/pay/send/delete.

CLI: `automation-toolkit beach-real-test-script`. Example: `examples/beach_real_test_script_demo.py`.

Scenarios:
- Lifeguard Setup Labels (beach_script)
- Flag Check Labels (beach_script)
- Lost Child Point Labels (beach_script)
- Heat Shade Labels (beach_script)
- Water Safety Labels (beach_script)
- Cleanup Labels (beach_script)
- Photo Evidence Labels (beach_evidence)
- Video Evidence Labels (beach_evidence)
- Timing Labels (beach_evidence)
- Lifeguard Feedback Labels (beach_evidence)
- Swimmer Safety Labels (beach_evidence)
- Return Form Labels (beach_evidence)
