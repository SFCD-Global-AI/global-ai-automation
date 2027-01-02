# Eldercare depth (plan/simulation)

Grand queue increment 304, v3.1993.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `eldercare_depth_work` and `eldercare_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: lift_or_restrain_elder, administer_medication, decide_care_plan, track_elder_without_consent.

Never: lift or restrain elder, administer medication, decide care plan, track elder without consent, buy/sell/pay/send/delete.

CLI: `automation-toolkit eldercare-depth`. Example: `examples/eldercare_depth_demo.py`.

Scenarios:
- Home Routine labels (eldercare_depth_work)
- Possible Fall Alert labels (eldercare_depth_work)
- Walk Companion labels (eldercare_depth_work)
- Meal Hydration labels (eldercare_depth_work)
- Family Call labels (eldercare_depth_work)
- Night Check labels (eldercare_depth_work)
- Shopping Draft labels (eldercare_depth_admin)
- Housekeeping labels (eldercare_depth_admin)
- Consent Review labels (eldercare_depth_admin)
- Accessibility labels (eldercare_depth_admin)
- Incident labels (eldercare_depth_admin)
- Handover labels (eldercare_depth_admin)
