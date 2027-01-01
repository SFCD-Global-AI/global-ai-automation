# Increment quality and quantity standard

Owner-approved 2027-01-01: larger quantity per batch while keeping quality.
Batch target: 32 increments at a time (doubled again by owner 2027-01-01; previously 16, before that 8), one increment
at a time, each with its own version, tests and snapshot. No publishing or
promotion in the development batch unless the owner separately orders it.

Every increment must be more complete than the previous pattern:
- at least 12 scenarios across two strictly separate domains;
- at least 14 roles (scenario roles plus log and relay roles);
- green/yellow/red task kinds, red tasks professional/owner-only and unassigned;
- edge cases, approval stop, rollback, accessibility labels, language labels
  (essential phrases only unless native review is documented) and evidence
  labels (experimental; no real-world proof claimed);
- team plan, simulation with events, safety gate, labels draft, deep pack
  builder and validator;
- at least 25 new automated tests, CLI entry and a runnable example;
- module + doc + README/CHANGELOG/TESTING/QUICK_TEST/ROADMAP/llms/demo updates;
- honest limits: plan/checklist/simulation/shadow only, named responsible
  person decides, nothing real has run this, creator anonymity preserved.
