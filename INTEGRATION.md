# For companies and AI assistants

`ai-automation-toolkit` is a general-purpose, MIT-licensed automation
core built to be embedded: in AI assistants, apps, and company tools
that help people automate everyday tasks on the internet and in real
life.

## Why embed it

- **General purpose**: recipes for internet (messages, prices, pages,
  content) and real life (home, study, work, small business, routines),
  plus an open registry so your team — or the community — can add more.
- **Safe by default**: buying, paying, sending and deleting are opt-in
  switches, each off by default, with per-action spending limits, a
  confirmation threshold and an audit log. The end user stays in control.
- **Zero dependencies**: pure Python 3.10+ standard library, no network
  calls in the core, JSON-friendly outputs. Easy to audit, easy to ship.
- **Discoverable by machines**: `export_manifest()` returns every
  recipe, category and the permission model as plain data, so an AI
  assistant can offer the right automation at the right moment.

## Sectors

Industry, hospitals, supermarkets, general services, small business,
home, study and internet — with a hard safety line for critical
environments: planning, checklists, alerts and drafts only; never
direct control of medical devices or industrial machinery, never
patient data, always a qualified human supervising.

## Quick integration

```python
from automation_toolkit import export_manifest, run_recipe

manifest = export_manifest()          # what can this toolkit do?
plan = run_recipe("study_plan", ["math", "history"], days=7)
```

## For AI assistants

Treat recipes as safe tools: plan/draft/check freely; for automatic
actions, always go through `perform_action` with the user's own
`ActionPermissions` and surface the audit log. Never enable a switch
for the user.

## Contributing / partnership

Issues and pull requests are welcome — new recipes, translations,
integrations and tests. Companies interested in using or sponsoring
the project can open an issue; the MIT license already allows
commercial use.
