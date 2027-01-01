# Migrant welcome logistics testable categories

Grand queue increment 94, v3.1783.0. Plan/simulation only, experimental; nothing real has run this.

Welcome pack, language, transport and appointment-label logistics apart from admin labels, consent first; never decides immigration status, gives legal advice, holds documents or tracks people.

Domains `welcome_logistics` and `welcome_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: decide_immigration_status, give_legal_advice, hold_identity_documents, track_people.

CLI: `automation-toolkit migrant-welcome` · Module: `automation_migrant_welcome.py` · Example: `examples/migrant_welcome_demo.py`
