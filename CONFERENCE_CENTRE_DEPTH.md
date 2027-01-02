# Conference centre depth (plan/simulation)

Grand queue increment 383, v3.2072.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `conference_centre_depth_work` and `conference_centre_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_conference_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real conference centre system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never collect attendee data, decide refunds or repair gas or electrical.

CLI: `automation-toolkit conference-centre-depth`. Example: `examples/conference_centre_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (conference_centre_depth_work)
- Memorial Wayfinding Labels (conference_centre_depth_work)
- Memorial Queue Labels (conference_centre_depth_work)
- Memorial Stock Labels (conference_centre_depth_work)
- Memorial Accessibility Labels (conference_centre_depth_work)
- Memorial Activity Labels (conference_centre_depth_work)
- Memorial Maintenance Labels (conference_centre_depth_admin)
- Memorial Lost Property Labels (conference_centre_depth_admin)
- Memorial Incident Labels (conference_centre_depth_admin)
- Memorial Event Labels (conference_centre_depth_admin)
- Memorial Volunteer Labels (conference_centre_depth_admin)
- Memorial Handover Labels (conference_centre_depth_admin)
