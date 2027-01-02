# Music studio depth (plan/simulation)

Grand queue increment 395, v3.2084.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `music_studio_depth_work` and `music_studio_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_music_studio_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real music studio system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never repair mains equipment, publish recordings or collect performer data.

CLI: `automation-toolkit music-studio-depth`. Example: `examples/music_studio_depth_demo.py`.

Scenarios:
- Music studio Intake Labels (music_studio_depth_work)
- Music studio Wayfinding Labels (music_studio_depth_work)
- Music studio Queue Labels (music_studio_depth_work)
- Music studio Stock Labels (music_studio_depth_work)
- Music studio Accessibility Labels (music_studio_depth_work)
- Music studio Activity Labels (music_studio_depth_work)
- Music studio Maintenance Labels (music_studio_depth_admin)
- Music studio Lost Property Labels (music_studio_depth_admin)
- Music studio Incident Labels (music_studio_depth_admin)
- Music studio Event Labels (music_studio_depth_admin)
- Music studio Volunteer Labels (music_studio_depth_admin)
- Music studio Handover Labels (music_studio_depth_admin)
