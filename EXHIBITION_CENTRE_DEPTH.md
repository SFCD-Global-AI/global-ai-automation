# Exhibition centre depth (plan/simulation)

Grand queue increment 384, v3.2073.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `exhibition_centre_depth_work` and `exhibition_centre_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_exhibition_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real exhibition centre system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never collect attendee data, decide refunds or operate rigging.

CLI: `automation-toolkit exhibition-centre-depth`. Example: `examples/exhibition_centre_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (exhibition_centre_depth_work)
- Memorial Wayfinding Labels (exhibition_centre_depth_work)
- Memorial Queue Labels (exhibition_centre_depth_work)
- Memorial Stock Labels (exhibition_centre_depth_work)
- Memorial Accessibility Labels (exhibition_centre_depth_work)
- Memorial Activity Labels (exhibition_centre_depth_work)
- Memorial Maintenance Labels (exhibition_centre_depth_admin)
- Memorial Lost Property Labels (exhibition_centre_depth_admin)
- Memorial Incident Labels (exhibition_centre_depth_admin)
- Memorial Event Labels (exhibition_centre_depth_admin)
- Memorial Volunteer Labels (exhibition_centre_depth_admin)
- Memorial Handover Labels (exhibition_centre_depth_admin)
