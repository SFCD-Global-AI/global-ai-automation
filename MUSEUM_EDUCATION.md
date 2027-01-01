# Museum education (plan/simulation)

Grand queue increment 148, v3.1837.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `museum_programs` and `museum_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: handle_fragile_artifact, restore_artifact, sell_collection_item, supervise_children_alone.

Never: handle fragile artifact, restore artifact, sell collection item, supervise children alone, buy/sell/pay/send/delete.

CLI: `automation-toolkit museum-education`. Example: `examples/museum_education_demo.py`.

Scenarios:
- Tour Labels (museum_programs)
- School Visit Labels (museum_programs)
- Accessibility Labels (museum_programs)
- Language Labels (museum_programs)
- Workshop Labels (museum_programs)
- Quiet Room Labels (museum_programs)
- Ticket Labels (museum_admin)
- Room Labels (museum_admin)
- Materials Labels (museum_admin)
- Volunteer Labels (museum_admin)
- Artifact Care Labels (museum_admin)
- Feedback Labels (museum_admin)
