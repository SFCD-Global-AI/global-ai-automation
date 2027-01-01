# Deepen home recipes (plan/simulation)

Grand queue increment 169, v3.1858.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `home_recipe_deepening` and `recipe_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: unlock_door_or_disable_alarm, repair_gas_or_electrics, auto_publish_recipe, remove_safety_stop.

Never: unlock door or disable alarm, repair gas or electrics, auto publish recipe, remove safety stop, buy/sell/pay/send/delete.

CLI: `automation-toolkit deepen-home-recipes`. Example: `examples/deepen_home_recipes_demo.py`.

Scenarios:
- Precondition Labels (home_recipe_deepening)
- Step Labels (home_recipe_deepening)
- Approval Stop Labels (home_recipe_deepening)
- Edge Case Labels (home_recipe_deepening)
- Rollback Labels (home_recipe_deepening)
- Evidence Labels (home_recipe_deepening)
- Priority Labels (recipe_admin)
- Review Labels (recipe_admin)
- Test Labels (recipe_admin)
- Language Labels (recipe_admin)
- Accessibility Labels (recipe_admin)
- Feedback Labels (recipe_admin)
