# Guided tours all audiences (plan/simulation)

Grand queue increment 272, v3.1961.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `guided_tours_all_audiences_work` and `guided_tours_all_audiences_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: collect_visitor_data, publish_without_review, claim_real_world_proof, bypass_approval_stops.

Never: collect visitor data, publish without review, claim real world proof, bypass approval stops, buy/sell/pay/send/delete.

CLI: `automation-toolkit guided-tours-all-audiences`. Example: `examples/guided_tours_all_audiences_demo.py`.

Scenarios:
- Audience labels (guided_tours_all_audiences_work)
- Tour step labels (guided_tours_all_audiences_work)
- Question labels (guided_tours_all_audiences_work)
- Offline labels (guided_tours_all_audiences_work)
- Gap labels (guided_tours_all_audiences_work)
- Evidence labels (guided_tours_all_audiences_work)
- Review labels (guided_tours_all_audiences_admin)
- Priority labels (guided_tours_all_audiences_admin)
- Test labels (guided_tours_all_audiences_admin)
- Language labels (guided_tours_all_audiences_admin)
- Accessibility labels (guided_tours_all_audiences_admin)
- Feedback labels (guided_tours_all_audiences_admin)
