# Alpine hut depth (plan/simulation)

Grand queue increment 464, v3.2153.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `alpine_hut_depth_work` and `alpine_hut_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_alpine_hut_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real alpine hut system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never lead climbs, repair gas systems or decide rescue.

CLI: `automation-toolkit alpine-hut-depth`. Example: `examples/alpine_hut_depth_demo.py`.

Scenarios:
- Alpine hut Intake Labels (alpine_hut_depth_work)
- Alpine hut Wayfinding Labels (alpine_hut_depth_work)
- Alpine hut Queue Labels (alpine_hut_depth_work)
- Alpine hut Stock Labels (alpine_hut_depth_work)
- Alpine hut Accessibility Labels (alpine_hut_depth_work)
- Alpine hut Activity Labels (alpine_hut_depth_work)
- Alpine hut Maintenance Labels (alpine_hut_depth_admin)
- Alpine hut Lost Property Labels (alpine_hut_depth_admin)
- Alpine hut Incident Labels (alpine_hut_depth_admin)
- Alpine hut Event Labels (alpine_hut_depth_admin)
- Alpine hut Volunteer Labels (alpine_hut_depth_admin)
- Alpine hut Handover Labels (alpine_hut_depth_admin)
