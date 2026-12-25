# SFCD GLOBAL AI AUTOMATION for general-purpose use

### ai-automation-toolkit — the open safety layer for automation

A **general-purpose automation toolkit for everyone**: open-source tools
to automate whatever needs automating — on the internet (messages,
prices, pages, content, files online) and in everyday real life (home,
study, work, small business, routines, errands) — safely, with a human
always in control.

**Status:** early (3.10.0), built in the open. Anyone can add a new
automation as a *recipe* (see below) — contributions welcome from
programmers everywhere: new recipes, translations, tests and ideas.

# SFCD GLOBAL AI AUTOMATION for general-purpose use

## One button. Every kind of help. Everyone in control.

Imagine pressing one button, answering five quick questions, and having a
trustworthy helper for almost everything in life: your home, your work,
your studies, your pets, your health routines, your business, your city,
your farm, your robots — and the internet. That is what this project is
building, in the open, for everyone, without exception.

**SFCD GLOBAL AI AUTOMATION for general-purpose use** is an open-source
safety and automation layer: hundreds of small, tested building blocks
called *recipes* that plan, check, remind, alert and supervise — while the
human being always stays in command.


## Vision

Big and ambitious: one open safety-and-automation layer for every person, every country, every AI and every robot. See [VISION.md](VISION.md).

## Principles

- **Human in control.** By default helpers only plan, draft and check.
  Automatic actions — buying, paying, sending, deleting — are opt-in
  switches the owner turns on, each separately, with optional spending
  limits, a confirmation threshold and an audit log. Default: all off.
- **Useful in real life.** Routines, reminders, notes, files, errands,
  study, small business and web watching — not only developer tasks.
- **AI-ready, AI-optional.** The core needs no API key and makes no network
  calls. Outputs are plain data any AI assistant or script can consume.
- **Zero required dependencies.** Pure Python 3.10+ standard library.

## What's inside (0.89.0)

| Helper | What it does |
|---|---|
| `plan_tasks` | Picks what fits in the time you have, by priority |
| `parse_reminder` | "call mom in 2 hours" / "ligar em 30 minutos" / FR / DE / IT → a time |
| `organize_files_plan` | Plans file organization without moving anything |
| `summarize_text` | Offline extractive summary, any language |
| `extract_action_items` | Pulls TODOs out of notes (EN/PT) |
| `content_changed` | Detects changes in watched pages/text |
| `checklist` | Tiny checklist with progress |
| `daily_briefing` | A short morning briefing from tasks + notes |
| `study_plan` | Topics spread over days with spaced review (+1/+3/+7) |
| `small_business_day` | Orders, follow-ups and closing checklist |
| `content_week` | Ideas → script → caption → review-then-post plan |
| `inbox_triage` | Classifies messages, suggests action, never sends |
| `price_watch` | Price drop / target check, no fetching, no buying |
| `home_routine` / `grocery_plan` / `bill_reminders` | Home, shopping and bills plans (real life) |
| `travel_checklist` / `habit_plan` / `budget_plan` | Trip, habit and budget plans (real life) |
| `web_watch_plan` / `backup_plan` | Polite page watching and backup plans (internet) |
| `evaluate_rules` / `workflow_plan` | If-this-then-that rules; workflows with filters and branches |
| `format_value` / `clean_records` / `form_to_rows` | Formatter, data cleaning, forms to spreadsheet rows |
| `schedule_plan` / `notification_plan` / `smart_home_scene` | Schedules, notifications, smart-home scenes (plans) |
| `split_expense` / `pomodoro_plan` / `meeting_agenda` / `rename_plan` | Bill split, focus cycles, agendas, batch rename plan |
| `link_list_plan` / `message_drafts_plan` | Clean link lists; personalized message drafts, never sent (internet) |
| `plant_watering_plan` / `pet_care_plan` / `document_expiry_plan` | Plants, pets and document-expiry warnings (real life / both) |
| `industrial_maintenance_plan` / `production_shift_plan` | Industry: maintenance and shift plans (controls no machine) |
| `hospital_shift_handover` / `hospital_supply_check` | Hospitals: handover checklist and supply alerts (no patient data) |
| `supermarket_stock_plan` / `supermarket_expiry_check` | Supermarkets: reorder and expiry plans |
| `service_order_plan` / `queue_plan` | General services: urgency ordering and queue waits |
| `medication_reminder_plan` / `appointment_prep_plan` | Own-schedule reminders (no dosage advice); appointment prep |
| `energy_saving_plan` / `waste_sorting_plan` | Energy-use estimate; recyclable/compost/trash sorting |
| `event_plan` / `job_application_plan` | Event quantities/budget; skill match, draft only |
| `delivery_route_plan` / `classroom_plan` | Delivery stops ordered; lesson plan skeleton |
| `plan_diff` / `approval_scope_check` / `rate_limit_plan` | Dry-run diff, approval bound to exact scope/expiry, polite rate limits |
| `hotel_housekeeping_order` / `robot_route_conflict_check` | Hospitality order (do-not-disturb respected); robot zone/time conflicts |
| `register_recipe` / `list_recipes` / `run_recipe` | Open registry: anyone adds a general-purpose automation, tagged `internet`, `real-life` or `both` |

## Add your own automation (open to everyone)

```python
from automation_toolkit import register_recipe, list_recipes, run_recipe

register_recipe("water_plants", lambda days: {"water_every_days": days},
                category="real-life", description="Watering routine")
print(list_recipes("internet"))   # automations for the internet
print(list_recipes("real-life"))  # automations for everyday life
print(run_recipe("water_plants", 3))
```

Recipes plan, draft and check. Automatic actions run only through
`perform_action` with the owner's switches on:

```python
from automation_toolkit import ActionPermissions, perform_action

perms = ActionPermissions(allow_purchases=True, max_amount=100,
                          confirm_above=50)  # sending/deleting stay off
perform_action("purchase", "notebook", my_buy_function, perms, amount=79.9)
# -> needs_confirmation (above 50); blocked if above 100 or switch off
print(perms.audit_log)  # every attempt recorded
```

## Quick start

```python
from automation_toolkit import Task, daily_briefing, parse_reminder

print(daily_briefing(
    [Task("write report", 60, priority=1), Task("gym", 45, priority=3)],
    notes="TODO: call Ana",
    available_minutes=120,
))
print(parse_reminder("water the plants in 3 days"))
```

Or use the friendly CLI (plans and drafts only, JSON out):

```bash
python -m automation_cli reminder "call mom in 2 hours"
python -m automation_cli organize photo.jpg report.pdf
python -m automation_cli price 100 79.9 --target 85
python -m automation_cli study math history --days 7
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- Clickable demo page in `docs/index.html` (reminder, price watch,
  study plan — runs fully in the browser, nothing is sent anywhere)
- More recipes from the community (see the recipe-ideas issue)
- Optional AI adapters (bring your own key) behind the same safe core

## For companies and AI assistants

Built to be embedded in AI assistants, apps and company tools:
`export_manifest()` describes every recipe and the permission model as
plain data. See [INTEGRATION.md](INTEGRATION.md).

See [ROADMAP.md](ROADMAP.md). Ideas and pull requests are welcome —
start with [CONTRIBUTING.md](CONTRIBUTING.md) and the good-first-issues.

## License

MIT. Use it, improve it, share it.
