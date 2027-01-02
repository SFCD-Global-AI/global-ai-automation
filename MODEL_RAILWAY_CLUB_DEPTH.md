# Model railway club depth (plan/simulation)

Grand queue increment 417, v3.2106.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `model_railway_club_depth_work` and `model_railway_club_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_model_railway_club_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real model railway club system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never operate real layouts for visitors, repair mains wiring or collect member data.

CLI: `automation-toolkit model-railway-club-depth`. Example: `examples/model_railway_club_depth_demo.py`.

Scenarios:
- Model railway club Intake Labels (model_railway_club_depth_work)
- Model railway club Wayfinding Labels (model_railway_club_depth_work)
- Model railway club Queue Labels (model_railway_club_depth_work)
- Model railway club Stock Labels (model_railway_club_depth_work)
- Model railway club Accessibility Labels (model_railway_club_depth_work)
- Model railway club Activity Labels (model_railway_club_depth_work)
- Model railway club Maintenance Labels (model_railway_club_depth_admin)
- Model railway club Lost Property Labels (model_railway_club_depth_admin)
- Model railway club Incident Labels (model_railway_club_depth_admin)
- Model railway club Event Labels (model_railway_club_depth_admin)
- Model railway club Volunteer Labels (model_railway_club_depth_admin)
- Model railway club Handover Labels (model_railway_club_depth_admin)
