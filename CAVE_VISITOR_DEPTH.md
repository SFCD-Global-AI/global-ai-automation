# Cave visitor depth (plan/simulation)

Grand queue increment 455, v3.2144.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `cave_visitor_depth_work` and `cave_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_cave_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real cave visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter unlit passages, touch formations or disturb bats.

CLI: `automation-toolkit cave-visitor-depth`. Example: `examples/cave_visitor_depth_demo.py`.

Scenarios:
- Cave visitor Intake Labels (cave_visitor_depth_work)
- Cave visitor Wayfinding Labels (cave_visitor_depth_work)
- Cave visitor Queue Labels (cave_visitor_depth_work)
- Cave visitor Stock Labels (cave_visitor_depth_work)
- Cave visitor Accessibility Labels (cave_visitor_depth_work)
- Cave visitor Activity Labels (cave_visitor_depth_work)
- Cave visitor Maintenance Labels (cave_visitor_depth_admin)
- Cave visitor Lost Property Labels (cave_visitor_depth_admin)
- Cave visitor Incident Labels (cave_visitor_depth_admin)
- Cave visitor Event Labels (cave_visitor_depth_admin)
- Cave visitor Volunteer Labels (cave_visitor_depth_admin)
- Cave visitor Handover Labels (cave_visitor_depth_admin)
