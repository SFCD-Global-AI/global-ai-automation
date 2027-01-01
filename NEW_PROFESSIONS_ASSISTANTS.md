# New professions assistants (plan/simulation)

Grand queue increment 110, v3.1799.0. Plan/simulation only, experimental; nothing real has run this.

Animal caretaker, tour guide, sports instructor, sound/light and archivist service labels apart from admin labels; never diagnoses animals, prescribes training, repairs electrics or destroys records.

Domains `profession_service` and `profession_admin` are kept strictly apart (tested). 8 scenarios, 10 roles, team plan + simulation + safety gate + labels draft. Red tasks are professional/owner-only and never assigned to a helper: diagnose_treat_animal, prescribe_training_load, repair_stage_electrics, destroy_archive_records.

CLI: `automation-toolkit new-professions-assistants` · Module: `automation_new_professions_assistants.py` · Example: `examples/new_professions_assistants_demo.py`
