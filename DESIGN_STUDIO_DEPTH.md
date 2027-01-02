# Design studio depth (plan/simulation)

Grand queue increment 400, v3.2089.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `design_studio_depth_work` and `design_studio_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_design_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real design studio system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never publish client work, delete project files or collect client data.

CLI: `automation-toolkit design-studio-depth`. Example: `examples/design_studio_depth_demo.py`.

Scenarios:
- Design studio Intake Labels (design_studio_depth_work)
- Design studio Wayfinding Labels (design_studio_depth_work)
- Design studio Queue Labels (design_studio_depth_work)
- Design studio Stock Labels (design_studio_depth_work)
- Design studio Accessibility Labels (design_studio_depth_work)
- Design studio Activity Labels (design_studio_depth_work)
- Design studio Maintenance Labels (design_studio_depth_admin)
- Design studio Lost Property Labels (design_studio_depth_admin)
- Design studio Incident Labels (design_studio_depth_admin)
- Design studio Event Labels (design_studio_depth_admin)
- Design studio Volunteer Labels (design_studio_depth_admin)
- Design studio Handover Labels (design_studio_depth_admin)
