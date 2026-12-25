# ai-automation-toolkit

Open-source AI automation tools to help people automate everyday tasks in
real life and on the internet — safely, with a human always in control.

**Status:** early (0.1.0), built in the open. Contributions welcome from
programmers everywhere: new automations, translations, tests and ideas.

## Principles

- **Human in control.** Helpers plan, draft and check. They never spend
  money, send messages, delete files or run arbitrary commands on their own.
- **Useful in real life.** Routines, reminders, notes, files, errands,
  study, small business and web watching — not only developer tasks.
- **AI-ready, AI-optional.** The core needs no API key and makes no network
  calls. Outputs are plain data any AI assistant or script can consume.
- **Zero required dependencies.** Pure Python 3.10+ standard library.

## What's inside (0.1.0)

| Helper | What it does |
|---|---|
| `plan_tasks` | Picks what fits in the time you have, by priority |
| `parse_reminder` | "call mom in 2 hours" / "ligar em 30 minutos" → a time |
| `organize_files_plan` | Plans file organization without moving anything |
| `summarize_text` | Offline extractive summary, any language |
| `extract_action_items` | Pulls TODOs out of notes (EN/PT) |
| `content_changed` | Detects changes in watched pages/text |
| `checklist` | Tiny checklist with progress |
| `daily_briefing` | A short morning briefing from tasks + notes |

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

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- More languages for reminders and action items
- Recipes: study routine, small-business day, content creator week,
  price/notice watching, inbox triage drafts
- Optional AI adapters (bring your own key) behind the same safe core
- A friendly CLI and a demo page

See [ROADMAP.md](ROADMAP.md). Ideas and pull requests are welcome —
start with [CONTRIBUTING.md](CONTRIBUTING.md) and the good-first-issues.

## License

MIT. Use it, improve it, share it.
