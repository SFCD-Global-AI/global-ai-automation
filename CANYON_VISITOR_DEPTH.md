# Canyon visitor depth (plan/simulation)

Grand queue increment 454, v3.2143.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `canyon_visitor_depth_work` and `canyon_visitor_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_canyon_visitor_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real canyon visitor system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never climb, enter flood channels or leave marked trails.

CLI: `automation-toolkit canyon-visitor-depth`. Example: `examples/canyon_visitor_depth_demo.py`.

Scenarios:
- Canyon visitor Intake Labels (canyon_visitor_depth_work)
- Canyon visitor Wayfinding Labels (canyon_visitor_depth_work)
- Canyon visitor Queue Labels (canyon_visitor_depth_work)
- Canyon visitor Stock Labels (canyon_visitor_depth_work)
- Canyon visitor Accessibility Labels (canyon_visitor_depth_work)
- Canyon visitor Activity Labels (canyon_visitor_depth_work)
- Canyon visitor Maintenance Labels (canyon_visitor_depth_admin)
- Canyon visitor Lost Property Labels (canyon_visitor_depth_admin)
- Canyon visitor Incident Labels (canyon_visitor_depth_admin)
- Canyon visitor Event Labels (canyon_visitor_depth_admin)
- Canyon visitor Volunteer Labels (canyon_visitor_depth_admin)
- Canyon visitor Handover Labels (canyon_visitor_depth_admin)
