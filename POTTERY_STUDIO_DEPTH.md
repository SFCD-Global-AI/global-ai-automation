# Pottery studio depth (plan/simulation)

Grand queue increment 392, v3.2081.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `pottery_studio_depth_work` and `pottery_studio_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_pottery_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real pottery studio system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate kilns, mix glazes or handle chemical materials.

CLI: `automation-toolkit pottery-studio-depth`. Example: `examples/pottery_studio_depth_demo.py`.

Scenarios:
- Pottery studio Intake Labels (pottery_studio_depth_work)
- Pottery studio Wayfinding Labels (pottery_studio_depth_work)
- Pottery studio Queue Labels (pottery_studio_depth_work)
- Pottery studio Stock Labels (pottery_studio_depth_work)
- Pottery studio Accessibility Labels (pottery_studio_depth_work)
- Pottery studio Activity Labels (pottery_studio_depth_work)
- Pottery studio Maintenance Labels (pottery_studio_depth_admin)
- Pottery studio Lost Property Labels (pottery_studio_depth_admin)
- Pottery studio Incident Labels (pottery_studio_depth_admin)
- Pottery studio Event Labels (pottery_studio_depth_admin)
- Pottery studio Volunteer Labels (pottery_studio_depth_admin)
- Pottery studio Handover Labels (pottery_studio_depth_admin)
