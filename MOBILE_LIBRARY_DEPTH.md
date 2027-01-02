# Mobile library depth (plan/simulation)

Grand queue increment 345, v3.2034.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `mobile_library_depth_work` and `mobile_library_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_mobile_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real mobile system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete.

CLI: `automation-toolkit mobile-library-depth`. Example: `examples/mobile_library_depth_demo.py`.

Scenarios:
- Mobile Intake Labels (mobile_library_depth_work)
- Mobile Wayfinding Labels (mobile_library_depth_work)
- Mobile Queue Labels (mobile_library_depth_work)
- Mobile Stock Labels (mobile_library_depth_work)
- Mobile Accessibility Labels (mobile_library_depth_work)
- Mobile Activity Labels (mobile_library_depth_work)
- Mobile Maintenance Labels (mobile_library_depth_admin)
- Mobile Lost Property Labels (mobile_library_depth_admin)
- Mobile Incident Labels (mobile_library_depth_admin)
- Mobile Event Labels (mobile_library_depth_admin)
- Mobile Volunteer Labels (mobile_library_depth_admin)
- Mobile Handover Labels (mobile_library_depth_admin)
