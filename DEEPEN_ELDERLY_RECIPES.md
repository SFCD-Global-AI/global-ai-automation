# Deepen elderly recipes (plan/simulation)

Grand queue increment 165, v3.1854.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `elderly_recipe_deepening` and `recipe_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: medicate_or_lift_person, track_person_without_consent, auto_publish_recipe, remove_safety_stop.

Never: medicate or lift person, track person without consent, auto publish recipe, remove safety stop, buy/sell/pay/send/delete.

CLI: `automation-toolkit deepen-elderly-recipes`. Example: `examples/deepen_elderly_recipes_demo.py`.

Scenarios:
- Precondition Labels (elderly_recipe_deepening)
- Step Labels (elderly_recipe_deepening)
- Approval Stop Labels (elderly_recipe_deepening)
- Edge Case Labels (elderly_recipe_deepening)
- Rollback Labels (elderly_recipe_deepening)
- Evidence Labels (elderly_recipe_deepening)
- Priority Labels (recipe_admin)
- Review Labels (recipe_admin)
- Test Labels (recipe_admin)
- Language Labels (recipe_admin)
- Accessibility Labels (recipe_admin)
- Feedback Labels (recipe_admin)
