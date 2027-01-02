# Classroom teacher robots depth (plan/simulation)

Grand queue increment 310, v3.1999.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size is 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `classroom_teacher_depth_work` and `classroom_teacher_depth_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: grade_or_discipline, supervise_children_alone, collect_child_data, decide_safeguarding.

Never: grade or discipline, supervise children alone, collect child data, decide safeguarding case, buy/sell/pay/send/delete.

CLI: `automation-toolkit classroom-teacher-depth`. Example: `examples/classroom_teacher_depth_demo.py`.

Scenarios:
- Guided Lesson labels (classroom_teacher_depth_work)
- Reading Aloud labels (classroom_teacher_depth_work)
- Language Practice labels (classroom_teacher_depth_work)
- Maths Manipulative labels (classroom_teacher_depth_work)
- Safe Science Observation labels (classroom_teacher_depth_work)
- Lesson Prep labels (classroom_teacher_depth_work)
- Visual Resource labels (classroom_teacher_depth_admin)
- Exercise Prep labels (classroom_teacher_depth_admin)
- Accessibility labels (classroom_teacher_depth_admin)
- Consent labels (classroom_teacher_depth_admin)
- Incident labels (classroom_teacher_depth_admin)
- Handover labels (classroom_teacher_depth_admin)
