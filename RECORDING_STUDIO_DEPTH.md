# Recording studio depth (plan/simulation)

Grand queue increment 396, v3.2085.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `recording_studio_depth_work` and `recording_studio_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_recording_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real recording studio system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never repair mains equipment, publish recordings or collect client data.

CLI: `automation-toolkit recording-studio-depth`. Example: `examples/recording_studio_depth_demo.py`.

Scenarios:
- Recording studio Intake Labels (recording_studio_depth_work)
- Recording studio Wayfinding Labels (recording_studio_depth_work)
- Recording studio Queue Labels (recording_studio_depth_work)
- Recording studio Stock Labels (recording_studio_depth_work)
- Recording studio Accessibility Labels (recording_studio_depth_work)
- Recording studio Activity Labels (recording_studio_depth_work)
- Recording studio Maintenance Labels (recording_studio_depth_admin)
- Recording studio Lost Property Labels (recording_studio_depth_admin)
- Recording studio Incident Labels (recording_studio_depth_admin)
- Recording studio Event Labels (recording_studio_depth_admin)
- Recording studio Volunteer Labels (recording_studio_depth_admin)
- Recording studio Handover Labels (recording_studio_depth_admin)
