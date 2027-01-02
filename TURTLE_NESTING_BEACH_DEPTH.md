# Turtle nesting beach depth (plan/simulation)

Grand queue increment 443, v3.2132.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `turtle_nesting_beach_depth_work` and `turtle_nesting_beach_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_turtle_nesting_beach_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real turtle nesting beach system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never touch turtles or eggs, enter nesting areas or use bright lights.

CLI: `automation-toolkit turtle-nesting-beach-depth`. Example: `examples/turtle_nesting_beach_depth_demo.py`.

Scenarios:
- Turtle nesting beach Intake Labels (turtle_nesting_beach_depth_work)
- Turtle nesting beach Wayfinding Labels (turtle_nesting_beach_depth_work)
- Turtle nesting beach Queue Labels (turtle_nesting_beach_depth_work)
- Turtle nesting beach Stock Labels (turtle_nesting_beach_depth_work)
- Turtle nesting beach Accessibility Labels (turtle_nesting_beach_depth_work)
- Turtle nesting beach Activity Labels (turtle_nesting_beach_depth_work)
- Turtle nesting beach Maintenance Labels (turtle_nesting_beach_depth_admin)
- Turtle nesting beach Lost Property Labels (turtle_nesting_beach_depth_admin)
- Turtle nesting beach Incident Labels (turtle_nesting_beach_depth_admin)
- Turtle nesting beach Event Labels (turtle_nesting_beach_depth_admin)
- Turtle nesting beach Volunteer Labels (turtle_nesting_beach_depth_admin)
- Turtle nesting beach Handover Labels (turtle_nesting_beach_depth_admin)
