# Teaching robots depth (plan/simulation)

Grand queue increment 309, v3.1998.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `teaching_robots_depth_work` and `teaching_robots_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: grade_or_discipline, supervise_children_alone, collect_child_data, decide_safeguarding.

Never: grade or discipline, supervise children alone, collect child data, decide safeguarding case, buy/sell/pay/send/delete.

CLI: `automation-toolkit teaching-robots-depth`. Example: `examples/teaching_robots_depth_demo.py`.

Scenarios:
- Classroom Assistant labels (teaching_robots_depth_work)
- Homework Club labels (teaching_robots_depth_work)
- Language Circle labels (teaching_robots_depth_work)
- Lab Prep Sealed labels (teaching_robots_depth_work)
- Book Shelving labels (teaching_robots_depth_work)
- Reading Room labels (teaching_robots_depth_work)
- Return Triage labels (teaching_robots_depth_admin)
- Storytelling labels (teaching_robots_depth_admin)
- Accessibility labels (teaching_robots_depth_admin)
- Consent labels (teaching_robots_depth_admin)
- Incident labels (teaching_robots_depth_admin)
- Handover labels (teaching_robots_depth_admin)
