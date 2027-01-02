# Rowing club depth (plan/simulation)

Grand queue increment 425, v3.2114.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `rowing_club_depth_work` and `rowing_club_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_rowing_club_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real rowing club system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never launch boats, rescue people or decide water safety.

CLI: `automation-toolkit rowing-club-depth`. Example: `examples/rowing_club_depth_demo.py`.

Scenarios:
- Rowing club Intake Labels (rowing_club_depth_work)
- Rowing club Wayfinding Labels (rowing_club_depth_work)
- Rowing club Queue Labels (rowing_club_depth_work)
- Rowing club Stock Labels (rowing_club_depth_work)
- Rowing club Accessibility Labels (rowing_club_depth_work)
- Rowing club Activity Labels (rowing_club_depth_work)
- Rowing club Maintenance Labels (rowing_club_depth_admin)
- Rowing club Lost Property Labels (rowing_club_depth_admin)
- Rowing club Incident Labels (rowing_club_depth_admin)
- Rowing club Event Labels (rowing_club_depth_admin)
- Rowing club Volunteer Labels (rowing_club_depth_admin)
- Rowing club Handover Labels (rowing_club_depth_admin)
