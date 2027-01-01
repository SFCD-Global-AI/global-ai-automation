# Deepen children recipes (plan/simulation)

Grand queue increment 166, v3.1855.0. Plan/simulation only, experimental; nothing real has run this.

Quality/quantity standard: see QUALITY_STANDARD.md — 12 scenarios, 14 roles, 25 tests, edge cases, rollback, accessibility/language/evidence labels. Batch size doubled to 32 increments (owner-approved 2027-01-01) while keeping this standard.

Domains `children_recipe_deepening` and `recipe_admin` are kept strictly apart (tested). Red tasks are professional/owner-only and never assigned: supervise_child_alone, collect_child_data, auto_publish_recipe, remove_safety_stop.

Never: supervise child alone, collect child data, auto publish recipe, remove safety stop, buy/sell/pay/send/delete.

CLI: `automation-toolkit deepen-children-recipes`. Example: `examples/deepen_children_recipes_demo.py`.

Scenarios:
- Precondition Labels (children_recipe_deepening)
- Step Labels (children_recipe_deepening)
- Approval Stop Labels (children_recipe_deepening)
- Edge Case Labels (children_recipe_deepening)
- Rollback Labels (children_recipe_deepening)
- Evidence Labels (children_recipe_deepening)
- Priority Labels (recipe_admin)
- Review Labels (recipe_admin)
- Test Labels (recipe_admin)
- Language Labels (recipe_admin)
- Accessibility Labels (recipe_admin)
- Feedback Labels (recipe_admin)
