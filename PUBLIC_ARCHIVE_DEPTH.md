# Public archive depth (plan/simulation)

Grand queue increment 385, v3.2074.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `public_archive_depth_work` and `public_archive_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: command_real_archive_system, collect_personal_data, decide_eligibility_or_refund, repair_gas_or_electrical.

Never: command real public archive system, collect personal data, decide eligibility or refund, repair gas or electrical, buy/sell/pay/send/delete; never restore or authenticate originals, disclose restricted records or destroy records.

CLI: `automation-toolkit public-archive-depth`. Example: `examples/public_archive_depth_demo.py`.

Scenarios:
- Public archive Intake Labels (public_archive_depth_work)
- Public archive Wayfinding Labels (public_archive_depth_work)
- Public archive Queue Labels (public_archive_depth_work)
- Public archive Stock Labels (public_archive_depth_work)
- Public archive Accessibility Labels (public_archive_depth_work)
- Public archive Activity Labels (public_archive_depth_work)
- Public archive Maintenance Labels (public_archive_depth_admin)
- Public archive Lost Property Labels (public_archive_depth_admin)
- Public archive Incident Labels (public_archive_depth_admin)
- Public archive Event Labels (public_archive_depth_admin)
- Public archive Volunteer Labels (public_archive_depth_admin)
- Public archive Handover Labels (public_archive_depth_admin)
