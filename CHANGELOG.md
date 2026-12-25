# Changelog

## [0.13.0] - 2026-12-25
- More audiences, plans/reminders only: medication_reminder_plan
  (person's own schedule, no dosage advice, low-stock alert),
  appointment_prep_plan, energy_saving_plan, waste_sorting_plan,
  event_plan, job_application_plan (draft only), delivery_route_plan
  and classroom_plan. Registered in the open recipe registry.

## [0.12.0] - 2026-12-25
- Recipes suggested by other AIs (ChatGPT, Claude, Gemini, Grok,
  DeepSeek and Kimi consulted; Qwen/Copilot blocked), implemented from
  scratch: redact_sensitive_data, check_scam, subscription_review,
  research_plan, compare_texts, make_quote, schedule_conflicts,
  flashcards, decision_matrix, inventory_plan.

## [0.11.0] - 2026-12-25
- Sector recipes for every audience: industry (preventive maintenance,
  shift production), hospitals (shift handover checklist with no patient
  data, supply alerts), supermarkets (reorder and expiry plans) and
  general services (urgency ordering, queue waits). Safety line: plans
  and checklists only — never controls medical devices or industrial
  machinery; qualified humans supervise. SECTORS added to the manifest.

## [0.10.0] - 2026-12-25
- More everyday recipes for both worlds: `link_list_plan` and
  `message_drafts_plan` (internet, drafts only) and
  `plant_watering_plan`, `pet_care_plan`, `document_expiry_plan`
  (real life / both) — all plans, human in control.
- Safety hardening of `perform_action`: a purchase/payment with an
  unknown amount can no longer bypass an owner limit (it asks for
  confirmation), and a failing handler is recorded as `failed` in the
  audit log instead of crashing silently. 41 tests.

## [0.9.0] - 2026-12-25
- Patterns people use most in popular automation tools, implemented
  from scratch as safe plans: if-this-then-that rules, workflows with
  filters/branches, formatter, data cleaning, schedules, smart-home
  scenes, form-to-spreadsheet rows, notification plans, bill splitting,
  pomodoro, meeting agendas and batch rename plans.

## [0.8.0] - 2026-12-25
- Built to be embedded: `export_manifest()` machine-readable manifest
  for AI assistants and companies, plus INTEGRATION.md explaining safe
  embedding, the opt-in permission model and partnership paths.

## [0.7.0] - 2026-12-25
- Opt-in automatic actions requested by the owner: `ActionPermissions`
  switches for purchases, payments, sending and deleting — each off by
  default, enabled separately by whoever runs the automation, with
  per-action spending limit, confirmation threshold and audit log.
  `perform_action` never calls the handler when blocked/unconfirmed.

## [0.6.0] - 2026-12-25
- More general-purpose recipes for both worlds: `home_routine`,
  `grocery_plan`, `bill_reminders`, `travel_checklist`, `habit_plan`,
  `budget_plan` (real life) and `web_watch_plan`, `backup_plan`
  (internet/both) — all plans only, human in control.

## [0.5.0] - 2026-12-25
- General-purpose vision: automation for everyone, on the internet and
  in everyday real life. Open recipe registry (`register_recipe`,
  `list_recipes`, `run_recipe`) with `internet` / `real-life` / `both`
  categories, so any programmer can add a new automation without
  editing the core. All built-in helpers pre-registered.

## [0.4.0] - 2026-12-25
- Clickable demo page (`docs/index.html`): reminder, price-watch and
  study-plan tryouts that run fully in the browser — nothing typed is
  sent anywhere, and nothing is bought or sent. 21 tests.

## [0.3.0] - 2026-12-25
- Friendly CLI (`automation_cli`, console script `automation-toolkit`):
  reminder, organize, price, study, actions and summarize commands,
  JSON out, plans/drafts only.
- Reminders and action items in French, German and Italian too
  (now EN/PT/ES/FR/DE/IT). CI runs the test suite on every push/PR.
  20 tests.

## [0.2.0] - 2026-12-25
- Recipes for real life: `study_plan` (spaced review), `small_business_day`,
  `content_week`, `inbox_triage` (drafts only, never sends) and
  `price_watch` (no fetching, no buying). Spanish reminders and
  weeks/semanas. 16 tests.

## [0.1.0] - 2026-12-25
- Safe core: task planning, reminders (EN/PT), file-organization plans,
  offline summaries, action items, change detection, checklists and a
  daily briefing. Zero required dependencies, human always in control.
