# Hot spring visitor depth (plan/simulation)

Grand queue increment 458, v3.2147.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `hot_spring_visitor_depth_work` and `hot_spring_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_hot_spring_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real hot spring visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never enter scalding pools, dive or alter spring flow.

CLI: `automation-toolkit hot-spring-visitor-depth`. Example: `examples/hot_spring_visitor_depth_demo.py`.

Scenarios:
- Hot spring visitor Intake Labels (hot_spring_visitor_depth_work)
- Hot spring visitor Wayfinding Labels (hot_spring_visitor_depth_work)
- Hot spring visitor Queue Labels (hot_spring_visitor_depth_work)
- Hot spring visitor Stock Labels (hot_spring_visitor_depth_work)
- Hot spring visitor Accessibility Labels (hot_spring_visitor_depth_work)
- Hot spring visitor Activity Labels (hot_spring_visitor_depth_work)
- Hot spring visitor Maintenance Labels (hot_spring_visitor_depth_admin)
- Hot spring visitor Lost Property Labels (hot_spring_visitor_depth_admin)
- Hot spring visitor Incident Labels (hot_spring_visitor_depth_admin)
- Hot spring visitor Event Labels (hot_spring_visitor_depth_admin)
- Hot spring visitor Volunteer Labels (hot_spring_visitor_depth_admin)
- Hot spring visitor Handover Labels (hot_spring_visitor_depth_admin)
