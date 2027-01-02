# Coral reef visitor depth (plan/simulation)

Grand queue increment 444, v3.2133.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `coral_reef_visitor_depth_work` and `coral_reef_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_coral_reef_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real coral reef visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never touch coral, dive or collect marine life.

CLI: `automation-toolkit coral-reef-visitor-depth`. Example: `examples/coral_reef_visitor_depth_demo.py`.

Scenarios:
- Coral reef visitor Intake Labels (coral_reef_visitor_depth_work)
- Coral reef visitor Wayfinding Labels (coral_reef_visitor_depth_work)
- Coral reef visitor Queue Labels (coral_reef_visitor_depth_work)
- Coral reef visitor Stock Labels (coral_reef_visitor_depth_work)
- Coral reef visitor Accessibility Labels (coral_reef_visitor_depth_work)
- Coral reef visitor Activity Labels (coral_reef_visitor_depth_work)
- Coral reef visitor Maintenance Labels (coral_reef_visitor_depth_admin)
- Coral reef visitor Lost Property Labels (coral_reef_visitor_depth_admin)
- Coral reef visitor Incident Labels (coral_reef_visitor_depth_admin)
- Coral reef visitor Event Labels (coral_reef_visitor_depth_admin)
- Coral reef visitor Volunteer Labels (coral_reef_visitor_depth_admin)
- Coral reef visitor Handover Labels (coral_reef_visitor_depth_admin)
