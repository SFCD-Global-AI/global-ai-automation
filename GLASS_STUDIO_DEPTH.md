# Glass studio depth (plan/simulation)

Grand queue increment 393, v3.2082.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `glass_studio_depth_work` and `glass_studio_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_glass_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real glass studio system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate furnaces, handle hot glass or repair burners.

CLI: `automation-toolkit glass-studio-depth`. Example: `examples/glass_studio_depth_demo.py`.

Scenarios:
- Glass studio Intake Labels (glass_studio_depth_work)
- Glass studio Wayfinding Labels (glass_studio_depth_work)
- Glass studio Queue Labels (glass_studio_depth_work)
- Glass studio Stock Labels (glass_studio_depth_work)
- Glass studio Accessibility Labels (glass_studio_depth_work)
- Glass studio Activity Labels (glass_studio_depth_work)
- Glass studio Maintenance Labels (glass_studio_depth_admin)
- Glass studio Lost Property Labels (glass_studio_depth_admin)
- Glass studio Incident Labels (glass_studio_depth_admin)
- Glass studio Event Labels (glass_studio_depth_admin)
- Glass studio Volunteer Labels (glass_studio_depth_admin)
- Glass studio Handover Labels (glass_studio_depth_admin)
