# Lifesaving beach robots depth (plan/simulation)

Grand queue increment 315, v3.2004.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `lifesaving_beach_depth_work` and `lifesaving_beach_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: perform_water_rescue, defibrillate, enter_rip_current, treat_casualty.

Never: perform water rescue, defibrillate, enter rip current, treat casualty, buy/sell/pay/send/delete.

CLI: `automation-toolkit lifesaving-beach-depth`. Example: `examples/lifesaving_beach_depth_demo.py`.

Scenarios:
- Swimmer Distress labels (lifesaving_beach_depth_work)
- Rip Current labels (lifesaving_beach_depth_work)
- Lost Child Official labels (lifesaving_beach_depth_work)
- Marine Hazard labels (lifesaving_beach_depth_work)
- Heat Sun labels (lifesaving_beach_depth_work)
- Boat Near Shore labels (lifesaving_beach_depth_work)
- Night Search Shore labels (lifesaving_beach_depth_admin)
- Pier Rock labels (lifesaving_beach_depth_admin)
- Patrol labels (lifesaving_beach_depth_admin)
- Equipment labels (lifesaving_beach_depth_admin)
- Incident labels (lifesaving_beach_depth_admin)
- Handover labels (lifesaving_beach_depth_admin)
