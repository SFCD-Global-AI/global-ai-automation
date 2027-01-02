# Community darkroom depth (plan/simulation)

Grand queue increment 415, v3.2104.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `community_darkroom_depth_work` and `community_darkroom_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_darkroom_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real community darkroom system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never handle photo chemicals, dispose waste or repair electrical equipment.

CLI: `automation-toolkit community-darkroom-depth`. Example: `examples/community_darkroom_depth_demo.py`.

Scenarios:
- Community darkroom Intake Labels (community_darkroom_depth_work)
- Community darkroom Wayfinding Labels (community_darkroom_depth_work)
- Community darkroom Queue Labels (community_darkroom_depth_work)
- Community darkroom Stock Labels (community_darkroom_depth_work)
- Community darkroom Accessibility Labels (community_darkroom_depth_work)
- Community darkroom Activity Labels (community_darkroom_depth_work)
- Community darkroom Maintenance Labels (community_darkroom_depth_admin)
- Community darkroom Lost Property Labels (community_darkroom_depth_admin)
- Community darkroom Incident Labels (community_darkroom_depth_admin)
- Community darkroom Event Labels (community_darkroom_depth_admin)
- Community darkroom Volunteer Labels (community_darkroom_depth_admin)
- Community darkroom Handover Labels (community_darkroom_depth_admin)
