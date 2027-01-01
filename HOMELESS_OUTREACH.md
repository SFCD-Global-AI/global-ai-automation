# Homeless outreach logistics testable categories

Grand queue increment 96, v3.1785.0. Plan/simulation only, experimental; nothing real has run this.

Outreach supply, meal, hygiene and referral label logistics apart from admin labels, consent and dignity first; never moves people on, decides housing eligibility, holds documents or tracks people.

Domains `outreach_logistics` and `outreach_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: move_people_on, decide_housing_eligibility, hold_identity_documents, track_people.

CLI: `automation-toolkit homeless-outreach` · Module: `automation_homeless_outreach.py` · Example: `examples/homeless_outreach_demo.py`
