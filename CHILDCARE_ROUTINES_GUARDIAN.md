# Childcare routines with guardian testable categories

Grand queue increment 91, v3.1780.0. Plan/simulation only, experimental; nothing real has run this.

Guardian-present routine, reading, play-learning and meal-reminder labels apart from guardian admin labels; never supervises children alone, disciplines, medicates or records/tracks children.

Domains `guardian_routines` and `guardian_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: supervise_children_alone, discipline_child, medicate_child, record_track_child.

CLI: `automation-toolkit childcare-routines-guardian` · Module: `automation_childcare_routines_guardian.py` · Example: `examples/childcare_routines_guardian_demo.py`
