# Art gallery depth (plan/simulation)

Grand queue increment 381, v3.2070.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `art_gallery_depth_work` and `art_gallery_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_art_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real gallery system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never restore, sell or authenticate artworks or collect visitor data.

CLI: `automation-toolkit art-gallery-depth`. Example: `examples/art_gallery_depth_demo.py`.

Scenarios:
- Memorial Intake Labels (art_gallery_depth_work)
- Memorial Wayfinding Labels (art_gallery_depth_work)
- Memorial Queue Labels (art_gallery_depth_work)
- Memorial Stock Labels (art_gallery_depth_work)
- Memorial Accessibility Labels (art_gallery_depth_work)
- Memorial Activity Labels (art_gallery_depth_work)
- Memorial Maintenance Labels (art_gallery_depth_admin)
- Memorial Lost Property Labels (art_gallery_depth_admin)
- Memorial Incident Labels (art_gallery_depth_admin)
- Memorial Event Labels (art_gallery_depth_admin)
- Memorial Volunteer Labels (art_gallery_depth_admin)
- Memorial Handover Labels (art_gallery_depth_admin)
