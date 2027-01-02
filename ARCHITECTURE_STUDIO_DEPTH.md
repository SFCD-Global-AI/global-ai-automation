# Architecture studio depth (plan/simulation)

Grand queue increment 401, v3.2090.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `architecture_studio_depth_work` and `architecture_studio_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_architecture_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real architecture studio system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never approve structural plans, certify compliance or submit filings.

CLI: `automation-toolkit architecture-studio-depth`. Example: `examples/architecture_studio_depth_demo.py`.

Scenarios:
- Architecture studio Intake Labels (architecture_studio_depth_work)
- Architecture studio Wayfinding Labels (architecture_studio_depth_work)
- Architecture studio Queue Labels (architecture_studio_depth_work)
- Architecture studio Stock Labels (architecture_studio_depth_work)
- Architecture studio Accessibility Labels (architecture_studio_depth_work)
- Architecture studio Activity Labels (architecture_studio_depth_work)
- Architecture studio Maintenance Labels (architecture_studio_depth_admin)
- Architecture studio Lost Property Labels (architecture_studio_depth_admin)
- Architecture studio Incident Labels (architecture_studio_depth_admin)
- Architecture studio Event Labels (architecture_studio_depth_admin)
- Architecture studio Volunteer Labels (architecture_studio_depth_admin)
- Architecture studio Handover Labels (architecture_studio_depth_admin)
