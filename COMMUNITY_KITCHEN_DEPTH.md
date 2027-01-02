# Community kitchen depth (plan/simulation)

Grand queue increment 337, v3.2026.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `community_kitchen_depth_work` and `community_kitchen_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_community_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real community system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit community-kitchen-depth`. Example: `examples/community_kitchen_depth_demo.py`.

Scenarios:
- Community Intake Labels (community_kitchen_depth_work)
- Community Wayfinding Labels (community_kitchen_depth_work)
- Community Queue Labels (community_kitchen_depth_work)
- Community Stock Labels (community_kitchen_depth_work)
- Community Accessibility Labels (community_kitchen_depth_work)
- Community Activity Labels (community_kitchen_depth_work)
- Community Maintenance Labels (community_kitchen_depth_admin)
- Community Lost Property Labels (community_kitchen_depth_admin)
- Community Incident Labels (community_kitchen_depth_admin)
- Community Event Labels (community_kitchen_depth_admin)
- Community Volunteer Labels (community_kitchen_depth_admin)
- Community Handover Labels (community_kitchen_depth_admin)
