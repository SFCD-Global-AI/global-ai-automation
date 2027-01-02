# Manufacturer shadow pilot guide (plan/simulation)

Grand queue increment 294, v3.1983.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `manufacturer_shadow_pilot_guide_work` and `manufacturer_shadow_pilot_guide_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: enable_motion, collect_personal_data, approval_stop_bypass, claim_real_world_proof.

Never: enable motion, collect personal data, bypass approval stops, claim real-world proof, buy/sell/pay/send/delete.

CLI: `automation-toolkit manufacturer-shadow-pilot-guide`. Example: `examples/manufacturer_shadow_pilot_guide_demo.py`.

Scenarios:
- Pilot Scope labels (manufacturer_shadow_pilot_guide_work)
- Site labels (manufacturer_shadow_pilot_guide_work)
- Observer Role labels (manufacturer_shadow_pilot_guide_work)
- Baseline labels (manufacturer_shadow_pilot_guide_work)
- Shadow Event labels (manufacturer_shadow_pilot_guide_work)
- Consent labels (manufacturer_shadow_pilot_guide_work)
- Incident Note labels (manufacturer_shadow_pilot_guide_admin)
- Metric labels (manufacturer_shadow_pilot_guide_admin)
- Review labels (manufacturer_shadow_pilot_guide_admin)
- Rollback labels (manufacturer_shadow_pilot_guide_admin)
- Handover labels (manufacturer_shadow_pilot_guide_admin)
- Feedback labels (manufacturer_shadow_pilot_guide_admin)
