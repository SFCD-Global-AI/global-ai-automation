"""ai-automation-toolkit: safe, practical automation helpers for everyday life.

Design principles:
- Human in control: by default helpers only plan, draft and check.
  Automatic actions (buying, paying, sending, deleting) exist only as
  explicit opt-in switches the owner turns on, each one separately,
  with optional spending limits and an audit log. Default: all off.
- No required dependencies and no network calls in the core.
- AI-ready: outputs are plain dicts/strings that any AI assistant, script
  or app can consume.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

__version__ = "0.18.0"

__all__ = [
    "Task",
    "plan_tasks",
    "parse_reminder",
    "organize_files_plan",
    "summarize_text",
    "extract_action_items",
    "content_changed",
    "daily_briefing",
    "checklist",
    "study_plan",
    "small_business_day",
    "content_week",
    "inbox_triage",
    "price_watch",
    "register_recipe",
    "list_recipes",
    "run_recipe",
    "home_routine",
    "grocery_plan",
    "bill_reminders",
    "travel_checklist",
    "habit_plan",
    "budget_plan",
    "web_watch_plan",
    "backup_plan",
    "ActionPermissions",
    "perform_action",
    "evaluate_rules",
    "workflow_plan",
    "format_value",
    "clean_records",
    "schedule_plan",
    "smart_home_scene",
    "form_to_rows",
    "notification_plan",
    "split_expense",
    "pomodoro_plan",
    "meeting_agenda",
    "rename_plan",
    "link_list_plan",
    "message_drafts_plan",
    "plant_watering_plan",
    "pet_care_plan",
    "document_expiry_plan",
    "industrial_maintenance_plan",
    "production_shift_plan",
    "hospital_shift_handover",
    "hospital_supply_check",
    "supermarket_stock_plan",
    "supermarket_expiry_check",
    "service_order_plan",
    "queue_plan",
    "SECTORS",
    "redact_sensitive_data",
    "check_scam",
    "subscription_review",
    "research_plan",
    "compare_texts",
    "make_quote",
    "schedule_conflicts",
    "flashcards",
    "decision_matrix",
    "inventory_plan",
    "medication_reminder_plan",
    "appointment_prep_plan",
    "energy_saving_plan",
    "waste_sorting_plan",
    "event_plan",
    "job_application_plan",
    "delivery_route_plan",
    "classroom_plan",
    "farm_irrigation_plan",
    "construction_safety_checklist",
    "warehouse_pick_plan",
    "hotel_housekeeping_plan",
    "restaurant_shift_plan",
    "grade_tracker",
    "workout_plan",
    "unit_converter",
    "password_strength",
    "csv_summary",
    "RobotTask",
    "robot_task_plan",
    "robot_fleet_schedule",
    "robot_battery_plan",
    "robot_safety_check",
    "human_approval_gate",
    "robot_path_plan",
    "robot_incident_log",
    "robot_shift_report",
    "emergency_kit_checklist",
    "water_intake_plan",
    "sleep_schedule_plan",
    "plant_disease_log",
    "vehicle_maintenance_plan",
    "home_cleaning_rotation",
    "study_revision_plan",
    "invoice_due_plan",
    "donation_plan",
    "accessibility_check",
    "ApprovalBox",
    "audit_hash_chain",
    "verify_audit_chain",
    "heartbeat_check",
    "circuit_breaker",
    "retail_price_check",
    "public_service_plan",
    "small_business_cashflow_plan",
    "volunteer_shift_plan",
    "lost_and_found_plan",
    "school_meal_plan",
    "export_manifest",
    "RECIPE_CATEGORIES",
]


@dataclass
class Task:
    title: str
    minutes: int = 30
    priority: int = 3  # 1 = highest
    energy: str = "medium"  # low | medium | high
    done: bool = False


def plan_tasks(tasks: list[Task], available_minutes: int) -> dict:
    """Pick what fits in the time you have, highest priority first.

    Returns the selected tasks in order, the deferred ones, and totals.
    Nothing is scheduled anywhere; this is a plan for a human to approve.
    """
    if available_minutes < 0:
        raise ValueError("available_minutes must be >= 0")
    pending = [t for t in tasks if not t.done]
    ordered = sorted(pending, key=lambda t: (t.priority, t.minutes))
    selected, deferred, used = [], [], 0
    for task in ordered:
        if task.minutes < 0:
            raise ValueError(f"task {task.title!r} has negative minutes")
        if used + task.minutes <= available_minutes:
            selected.append(task)
            used += task.minutes
        else:
            deferred.append(task)
    return {
        "selected": [t.title for t in selected],
        "deferred": [t.title for t in deferred],
        "used_minutes": used,
        "free_minutes": available_minutes - used,
    }


# Reminder phrases: EN / PT / ES / FR / DE / IT.
# "call mom in 2 hours", "ligar em 30 minutos", "llamar en 2 horas",
# "appeler maman dans 2 heures", "Mama in 2 Stunden anrufen" (unit last),
# "chiamare mamma tra 2 ore".
_REMINDER_RE = re.compile(
    r"^(?P<what>.+?)\s+(?:in|em|en|dans|tra)\s+(?P<amount>\d+)\s*"
    r"(?P<unit>min|minutes?|minutos?|minuten|minuti|"
    r"h|hours?|horas?|heures?|stunden|ore|ora|"
    r"d|days?|dias?|días?|jours?|tage?n?|giorni|giorno|"
    r"weeks?|semanas?|semaines?|wochen|settimane?)$",
    re.IGNORECASE,
)

_MINUTE_UNITS = {"min", "minute", "minutes", "minuto", "minutos",
                 "minuten", "minuti"}
_HOUR_UNITS = {"h", "hour", "hours", "hora", "horas", "heure", "heures",
               "stunden", "ore", "ora"}
_WEEK_UNITS = {"week", "weeks", "semana", "semanas", "semaine", "semaines",
               "wochen", "settimana", "settimane"}


def parse_reminder(text: str, now: datetime | None = None) -> dict:
    """Parse 'call mom in 2 hours' / 'ligar para mãe em 30 minutos'.

    Returns {'what': ..., 'when': datetime}. Raises ValueError if the
    phrase is not understood, instead of guessing.
    """
    match = _REMINDER_RE.match(text.strip())
    if not match:
        raise ValueError(f"could not parse reminder: {text!r}")
    amount = int(match.group("amount"))
    unit = match.group("unit").lower()
    if unit in _MINUTE_UNITS:
        delta = timedelta(minutes=amount)
    elif unit in _HOUR_UNITS:
        delta = timedelta(hours=amount)
    elif unit in _WEEK_UNITS:
        delta = timedelta(weeks=amount)
    else:
        delta = timedelta(days=amount)
    base = now or datetime.now()
    return {"what": match.group("what").strip(), "when": base + delta}


_CATEGORY_BY_SUFFIX = {
    ".jpg": "images", ".jpeg": "images", ".png": "images", ".gif": "images",
    ".pdf": "documents", ".doc": "documents", ".docx": "documents",
    ".txt": "documents", ".md": "documents", ".xlsx": "spreadsheets",
    ".csv": "spreadsheets", ".mp4": "videos", ".mov": "videos",
    ".mp3": "audio", ".wav": "audio", ".zip": "archives",
}


def organize_files_plan(paths: list[str]) -> dict[str, list[str]]:
    """Plan how files would be organized, without moving anything.

    Returns {category: [paths]}. A human (or a reviewed script) applies it.
    """
    plan: dict[str, list[str]] = {}
    for raw in paths:
        category = _CATEGORY_BY_SUFFIX.get(Path(raw).suffix.lower(), "other")
        plan.setdefault(category, []).append(raw)
    return plan


def summarize_text(text: str, max_sentences: int = 3) -> str:
    """Extractive summary: the sentences with the most repeated keywords.

    Works offline in any language that uses sentence punctuation.
    """
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    if len(sentences) <= max_sentences:
        return " ".join(sentences)
    words = re.findall(r"\w+", text.lower())
    freq: dict[str, int] = {}
    for word in words:
        if len(word) > 3:
            freq[word] = freq.get(word, 0) + 1

    def score(sentence: str) -> int:
        return sum(freq.get(w, 0) for w in re.findall(r"\w+", sentence.lower()))

    ranked = sorted(range(len(sentences)), key=lambda i: score(sentences[i]), reverse=True)
    keep = sorted(ranked[:max_sentences])
    return " ".join(sentences[i] for i in keep)


_ACTION_RE = re.compile(
    r"^(?:[-*]\s*)?(?:todo|to do|action|ação|fazer|lembrar de|remember to|"
    r"à faire|penser à|zu tun|nicht vergessen|da fare|ricorda di|"
    r"recordar|pendiente)\s*[:\-]?\s*(.+)$",
    re.IGNORECASE,
)


def extract_action_items(text: str) -> list[str]:
    """Pull action items out of notes, in English or Portuguese."""
    items = []
    for line in text.splitlines():
        match = _ACTION_RE.match(line.strip())
        if match:
            items.append(match.group(1).strip())
    return items


def content_changed(previous: str, current: str) -> dict:
    """Tell whether watched content changed, with stable fingerprints.

    Useful for price pages, job listings, school notices and any page a
    person checks by hand today. Fetching is left to the caller.
    """
    def fingerprint(value: str) -> str:
        normalized = re.sub(r"\s+", " ", value).strip().lower()
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]

    before, after = fingerprint(previous), fingerprint(current)
    return {"changed": before != after, "before": before, "after": after}


def checklist(items: list[str], done: list[str] | None = None) -> dict:
    """A tiny checklist with progress, for routines and errands."""
    done_set = set(done or [])
    rows = [{"item": item, "done": item in done_set} for item in items]
    finished = sum(1 for row in rows if row["done"])
    return {
        "items": rows,
        "done": finished,
        "total": len(rows),
        "percent": round(100 * finished / len(rows)) if rows else 100,
    }


def daily_briefing(tasks: list[Task], notes: str = "", available_minutes: int = 480) -> str:
    """Compose a short morning briefing from tasks and notes."""
    plan = plan_tasks(tasks, available_minutes)
    lines = ["Today, in order:"]
    lines += [f"- {title}" for title in plan["selected"]] or ["- (nothing scheduled)"]
    if plan["deferred"]:
        lines.append("Deferred: " + ", ".join(plan["deferred"]))
    actions = extract_action_items(notes)
    if actions:
        lines.append("From your notes:")
        lines += [f"- {action}" for action in actions]
    lines.append(f"Planned: {plan['used_minutes']} min, free: {plan['free_minutes']} min.")
    return "\n".join(lines)


# --- 0.2 recipes for real life (plans and drafts only, never actions) ---

def study_plan(topics: list[str], days: int = 7, minutes_per_day: int = 60) -> list[dict]:
    """Spread topics over days with spaced review (day +1, +3, +7).

    Returns a day-by-day plan for a human to follow or adjust; nothing is
    scheduled in any calendar.
    """
    clean = [t.strip() for t in topics if t and t.strip()]
    if not clean:
        raise ValueError("topics must not be empty")
    if days < 1 or minutes_per_day < 1:
        raise ValueError("days and minutes_per_day must be >= 1")
    plan = []
    for day in range(1, days + 1):
        new = [clean[i] for i in range(len(clean)) if i % days == day - 1]
        review = []
        for offset in (1, 3, 7):
            source_day = day - offset
            if source_day >= 1:
                review += [clean[i] for i in range(len(clean)) if i % days == source_day - 1]
        # Keep order, drop duplicates and anything already new today.
        seen, reviews = set(new), []
        for topic in review:
            if topic not in seen:
                seen.add(topic)
                reviews.append(topic)
        plan.append({"day": day, "new": new, "review": reviews,
                     "minutes": minutes_per_day})
    return plan


def small_business_day(orders: list[str] | None = None,
                       follow_ups: list[str] | None = None) -> dict:
    """A closing-day checklist for a small business. Draft only."""
    items = (
        [f"Confirm order: {o}" for o in (orders or [])]
        + [f"Follow up: {f}" for f in (follow_ups or [])]
        + ["Check stock of best sellers", "Record today's sales",
           "Reply to pending customer messages (review each draft first)",
           "Prepare tomorrow's top 3 tasks"]
    )
    return checklist(items)


def content_week(ideas: list[str], posts_per_week: int = 5) -> list[dict]:
    """Turn raw ideas into a week plan: idea -> script -> caption -> post.

    A plan only; nothing is published anywhere.
    """
    clean = [i.strip() for i in ideas if i and i.strip()]
    if not clean:
        raise ValueError("ideas must not be empty")
    if posts_per_week < 1:
        raise ValueError("posts_per_week must be >= 1")
    stages = ["script", "record/design", "caption + hashtags", "review, then post"]
    return [
        {"slot": n + 1, "idea": clean[n % len(clean)],
         "steps": [f"{stage}: {clean[n % len(clean)]}" for stage in stages]}
        for n in range(posts_per_week)
    ]


_URGENT_WORDS = ("urgent", "urgente", "asap", "immediately", "deadline",
                 "prazo", "hoje", "today", "overdue", "vencido")
_NEWSLETTER_WORDS = ("newsletter", "unsubscribe", "descadastrar", "promo",
                     "oferta", "discount", "desconto", "% off")


def inbox_triage(messages: list[dict]) -> list[dict]:
    """Classify messages and suggest a next step. Never sends anything.

    Each message is {'subject': ..., 'body': ...} (either may be missing).
    Returns the same order with 'category' and a human 'suggested_action'.
    """
    results = []
    for message in messages:
        text = f"{message.get('subject', '')} {message.get('body', '')}".lower()
        if any(word in text for word in _URGENT_WORDS):
            category, action = "urgent", "Read now and reply personally."
        elif any(word in text for word in _NEWSLETTER_WORDS):
            category, action = "newsletter", "Skim later or unsubscribe."
        elif "?" in text:
            category, action = "question", "Draft a reply and review before sending."
        else:
            category, action = "other", "Read when you have a free moment."
        results.append({**message, "category": category,
                        "suggested_action": action})
    return results


def price_watch(previous_price: float, current_price: float,
                target_price: float | None = None) -> dict:
    """Compare two prices a human (or their own fetcher) collected.

    No fetching and no buying: just tells whether the target was reached.
    """
    if previous_price < 0 or current_price < 0:
        raise ValueError("prices must be >= 0")
    change = current_price - previous_price
    percent = round(100 * change / previous_price, 2) if previous_price else 0.0
    return {
        "previous": previous_price,
        "current": current_price,
        "change": round(change, 2),
        "percent": percent,
        "dropped": current_price < previous_price,
        "target_reached": target_price is not None and current_price <= target_price,
    }



# --- General-purpose recipes: real life and internet ----------------------

def home_routine(rooms: list[str], minutes_per_room: int = 15) -> dict:
    """Plan a home cleaning/organizing round. Moves nothing."""
    if minutes_per_room <= 0:
        raise ValueError("minutes_per_room must be > 0")
    steps = [{"room": r, "minutes": minutes_per_room,
              "task": f"Tidy and clean: {r}"} for r in rooms]
    return {"steps": steps, "total_minutes": minutes_per_room * len(rooms)}


def grocery_plan(items: list[str], budget: float | None = None) -> dict:
    """Organize a shopping list (dedupe, sort) with an optional budget note."""
    seen = {}
    for i in items:
        if i.strip():
            seen.setdefault(i.strip().lower(), i.strip())
    clean = sorted(seen.values(), key=str.lower)
    return {"items": clean, "count": len(clean), "budget": budget,
            "note": "Check prices in store; nothing is bought automatically."}


def bill_reminders(bills: list[dict], today=None) -> list[dict]:
    """Sort bills by due date and flag what needs attention. Pays nothing.

    Each bill: {'name': ..., 'due': 'YYYY-MM-DD', 'amount': optional}.
    """
    from datetime import date as _date
    today = today or _date.today()
    out = []
    for b in bills:
        due = _date.fromisoformat(str(b["due"]))
        days = (due - today).days
        out.append({**b, "days_until_due": days,
                    "status": "overdue" if days < 0 else
                              "due_soon" if days <= 3 else "scheduled"})
    return sorted(out, key=lambda b: b["days_until_due"])


def travel_checklist(destination: str, days: int = 3) -> dict:
    """A packing/prep checklist plan for a trip. Books nothing."""
    if days <= 0:
        raise ValueError("days must be > 0")
    base = ["documents", "phone charger", "medicines", "toiletries",
            f"clothes for {days} days", "comfortable shoes"]
    return {"destination": destination, "days": days,
            "checklist": checklist(base)}


def habit_plan(habit: str, days: int = 21, minutes: int = 10) -> list[dict]:
    """A small daily habit plan that grows gently. Sends no reminders."""
    if days <= 0 or minutes <= 0:
        raise ValueError("days and minutes must be > 0")
    return [{"day": d + 1, "habit": habit,
             "minutes": minutes + (5 if d >= 7 else 0) + (5 if d >= 14 else 0)}
            for d in range(days)]


def budget_plan(income: float, expenses: dict) -> dict:
    """Summarize a monthly budget. Moves no money, gives no financial advice."""
    if income < 0 or any(v < 0 for v in expenses.values()):
        raise ValueError("amounts must be >= 0")
    total = round(sum(expenses.values()), 2)
    return {"income": income, "expenses_total": total,
            "remaining": round(income - total, 2),
            "by_category": dict(sorted(expenses.items(),
                                       key=lambda kv: -kv[1]))}


def web_watch_plan(urls: list[str], check_every_hours: int = 24) -> dict:
    """Plan polite page watching (respect site terms). Fetches nothing."""
    if check_every_hours < 1:
        raise ValueError("check at most once per hour per site")
    return {"urls": list(dict.fromkeys(urls)),
            "check_every_hours": check_every_hours,
            "note": "Respect each site's terms and rate limits; "
                    "a human reviews every change before acting."}


def backup_plan(paths: list[str], copies: int = 2) -> dict:
    """Plan backups of important files. Copies/deletes nothing."""
    if copies < 1:
        raise ValueError("copies must be >= 1")
    return {"files": list(paths), "copies": copies,
            "advice": "Keep one copy offline or in another place; "
                      "test restoring before you need it."}




# --- Patterns inspired by popular automation tools (original code) --------
# Trigger -> condition/filter -> action, branching workflows, formatters,
# schedules, data cleaning, smart-home scenes and notifications are the
# patterns people use most in tools like Zapier, IFTTT, Make, n8n and
# Home Assistant. Implemented here from scratch as safe plans: automatic
# actions still go through perform_action and the owner's switches.

def evaluate_rules(event: dict, rules: list[dict]) -> list[dict]:
    """If-this-then-that: which rules fire for an event?

    Rule: {'name':..., 'when': {'field': value, ...}, 'then': 'action text'}
    A rule fires when every 'when' field equals the event's value.
    Returns firing rules as plans; executes nothing.
    """
    fired = []
    for rule in rules:
        when = rule.get("when", {})
        if all(event.get(k) == v for k, v in when.items()):
            fired.append({"rule": rule.get("name", ""),
                          "action": rule.get("then", ""),
                          "status": "planned"})
    return fired


def workflow_plan(steps: list[dict]) -> dict:
    """Validate a multi-step workflow with filters and branches.

    Step: {'name':..., 'type': 'action'|'filter'|'branch', ...}
    Returns the ordered plan; runs nothing.
    """
    allowed = {"action", "filter", "branch"}
    for step in steps:
        if step.get("type", "action") not in allowed:
            raise ValueError(f"step type must be one of {allowed}")
        if not step.get("name"):
            raise ValueError("every step needs a name")
    return {"steps": steps, "count": len(steps),
            "note": "Filters stop the flow when a condition fails; "
                    "branches choose a path. Automatic steps need the "
                    "owner's switches via perform_action."}


def format_value(value, kind: str = "text") -> str:
    """Formatter: clean text, numbers and dates for other apps."""
    if kind == "text":
        return " ".join(str(value).split())
    if kind == "number":
        return f"{float(value):,.2f}"
    if kind == "date":
        from datetime import date as _d
        return _d.fromisoformat(str(value)).strftime("%d/%m/%Y")
    if kind == "upper":
        return str(value).upper()
    if kind == "lower":
        return str(value).lower()
    raise ValueError("kind must be text, number, date, upper or lower")


def clean_records(records: list[dict], required: list[str] | None = None) -> dict:
    """Data cleaning: trim strings, drop exact duplicates, flag missing."""
    seen, clean, incomplete = set(), [], []
    for rec in records:
        row = {k: (v.strip() if isinstance(v, str) else v)
               for k, v in rec.items()}
        key = tuple(sorted((k, str(v)) for k, v in row.items()))
        if key in seen:
            continue
        seen.add(key)
        if required and any(not row.get(f) for f in required):
            incomplete.append(row)
        else:
            clean.append(row)
    return {"clean": clean, "incomplete": incomplete,
            "removed_duplicates": len(records) - len(clean) - len(incomplete)}


def schedule_plan(task: str, every: str = "day", at: str = "09:00") -> dict:
    """Plan a recurring schedule (day/week/month). Runs nothing itself."""
    if every not in ("day", "week", "month"):
        raise ValueError("every must be day, week or month")
    hh, _, mm = at.partition(":")
    if not (hh.isdigit() and mm.isdigit() and 0 <= int(hh) < 24
            and 0 <= int(mm) < 60):
        raise ValueError("at must be HH:MM")
    return {"task": task, "every": every, "at": at,
            "note": "Hand this plan to your scheduler or AI assistant."}


def smart_home_scene(name: str, devices: list[dict]) -> dict:
    """Plan a smart-home scene. Controls no device by itself.

    Device: {'device': 'living room light', 'set': 'on, warm, 60%'}
    """
    return {"scene": name, "devices": devices,
            "note": "A human or their home hub applies the scene; "
                    "review before anything switches."}


def form_to_rows(submissions: list[dict], fields: list[str]) -> list[list]:
    """Turn form submissions into spreadsheet rows (header first)."""
    rows = [list(fields)]
    for sub in submissions:
        rows.append([sub.get(f, "") for f in fields])
    return rows


def notification_plan(message: str, channels: list[str],
                      urgent: bool = False) -> dict:
    """Plan who gets notified where. Sends nothing (see perform_action)."""
    return {"message": message, "channels": list(dict.fromkeys(channels)),
            "urgent": urgent,
            "note": "Sending needs the owner's allow_sending switch."}


def split_expense(total: float, people: list[str]) -> dict:
    """Split a bill evenly, exact to the cent."""
    if total < 0 or not people:
        raise ValueError("total must be >= 0 and people non-empty")
    import math as _m
    if isinstance(total, bool) or not _m.isfinite(float(total)):
        raise ValueError("total must be a finite number")
    cents = round(total * 100)
    base, extra = divmod(cents, len(people))
    result: dict[str, float] = {}
    for i, person in enumerate(people):
        share = (base + (1 if i < extra else 0)) / 100
        result[person] = round(result.get(person, 0) + share, 2)
    return result


def pomodoro_plan(cycles: int = 4, focus: int = 25, rest: int = 5) -> list[dict]:
    """Focus/rest cycles plan."""
    if cycles <= 0 or focus <= 0 or rest < 0:
        raise ValueError("cycles and focus must be > 0")
    plan = []
    for i in range(cycles):
        plan.append({"cycle": i + 1, "focus_minutes": focus,
                     "rest_minutes": rest if i < cycles - 1 else 15})
    return plan


def meeting_agenda(topic: str, items: list[str], minutes: int = 30) -> dict:
    """Split meeting time across agenda items."""
    if minutes <= 0 or not items:
        raise ValueError("minutes must be > 0 and items non-empty")
    each = round(minutes / len(items), 1)
    return {"topic": topic, "total_minutes": minutes,
            "items": [{"item": i, "minutes": each} for i in items]}


def rename_plan(paths: list[str], prefix: str = "", start: int = 1) -> list[dict]:
    """Plan batch file renaming. Renames nothing."""
    plan = []
    for i, path in enumerate(paths):
        p = Path(path)
        new = f"{prefix}{start + i:03d}{p.suffix}" if prefix else p.name
        plan.append({"from": path, "to": str(p.with_name(new))})
    return plan


# --- More everyday recipes (internet + real life) ------------------------

def link_list_plan(urls: list[str]) -> dict:
    """Clean a list of links: trim, drop duplicates and tracking noise.

    Fetches nothing. Returns the tidy list plus what was removed, so a
    human can review before saving or sharing it anywhere.
    """
    from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
    tracking = {"utm_source", "utm_medium", "utm_campaign", "utm_term",
                "utm_content", "fbclid", "gclid"}
    clean, removed = [], 0
    for raw in urls:
        url = raw.strip()
        if not url:
            removed += 1
            continue
        parts = urlsplit(url)
        if parts.scheme in ("http", "https") and parts.netloc:
            query = urlencode([(k, v) for k, v in parse_qsl(parts.query)
                               if k not in tracking])
            url = urlunsplit((parts.scheme, parts.netloc, parts.path,
                              query, ""))
        if url in clean:
            removed += 1
        else:
            clean.append(url)
    return {"links": clean, "removed": removed,
            "note": "Review before sharing; nothing was fetched."}


def message_drafts_plan(template: str, people: list[dict]) -> list[dict]:
    """Draft one personalized message per person. Sends nothing.

    Template uses {name} placeholders filled from each dict; a missing
    field is left visible as {field} so the human notices before sending.
    """
    drafts = []
    for person in people:
        text = template
        for key, value in person.items():
            text = text.replace("{" + key + "}", str(value))
        drafts.append({"to": person.get("name", ""), "draft": text,
                       "status": "draft_only"})
    return drafts


def plant_watering_plan(plants: list[dict]) -> list[dict]:
    """Watering routine from each plant's interval in days.

    Plant: {'name': 'fern', 'every_days': 3}. Plan only; a human or a
    home hub the owner controls does the watering.
    """
    plan = []
    for plant in plants:
        days = int(plant.get("every_days", 7))
        if days <= 0:
            raise ValueError("every_days must be > 0")
        plan.append({"plant": plant.get("name", ""),
                     "water_every_days": days,
                     "reminder": f"Water {plant.get('name', 'plant')} "
                                 f"every {days} day(s); check the soil first."})
    return sorted(plan, key=lambda p: p["water_every_days"])


def pet_care_plan(pet: str, feedings_per_day: int = 2,
                  walks_per_day: int = 2) -> dict:
    """Simple daily pet-care checklist plan. A human does every step."""
    if feedings_per_day <= 0 or walks_per_day < 0:
        raise ValueError("feedings_per_day must be > 0, walks_per_day >= 0")
    return {"pet": pet,
            "checklist": [f"Feed {pet} ({feedings_per_day}x/day, fresh water)",
                          f"Walk/play with {pet} ({walks_per_day}x/day)",
                          "Check litter/bedding and clean if needed"],
            "note": "Adjust to your vet's guidance; this is a reminder "
                    "plan, not medical advice."}


def document_expiry_plan(documents: list[dict], today=None,
                         warn_days: int = 30) -> list[dict]:
    """Flag documents expiring soon (ID, passport, license, warranty).

    Document: {'name': 'passport', 'expires': '2027-01-31'}.
    Renews nothing; it only sorts and warns so the human can act in time.
    """
    from datetime import date as _date
    today = today or _date.today()
    plan = []
    for doc in documents:
        expires = _date.fromisoformat(str(doc["expires"]))
        days_left = (expires - today).days
        plan.append({"name": doc.get("name", ""), "expires": str(expires),
                     "days_left": days_left,
                     "status": ("expired" if days_left < 0 else
                                "renew_soon" if days_left <= warn_days
                                else "ok")})
    return sorted(plan, key=lambda d: d["days_left"])



# --- Sector recipes: industry, hospitals, supermarkets, services ---------
# Built for every audience, with a hard safety line: in hospitals and
# industry this toolkit plans, checklists and drafts only. It never
# controls medical devices or industrial machinery, never stores patient
# data, and a qualified human supervises and approves every step.
# Companies embed it as the planning/notification layer around their own
# certified systems.

SECTORS = ("industry", "hospital", "supermarket", "services",
           "small-business", "home", "study", "internet",
           "agriculture", "construction", "logistics", "hospitality",
           "education", "fitness", "retail", "public-services")


def industrial_maintenance_plan(machines: list[dict]) -> dict:
    """Preventive-maintenance plan. Controls no machine.

    Machine: {'name':..., 'every_days': int, 'last_done': 'YYYY-MM-DD'}
    """
    from datetime import date as _d, timedelta as _td
    items = []
    for m in machines:
        due = _d.fromisoformat(str(m["last_done"])) + _td(days=int(m["every_days"]))
        items.append({"machine": m["name"], "next_due": due.isoformat(),
                      "checklist": ["lock out / tag out", "inspect",
                                    "lubricate/replace wear parts",
                                    "test run supervised", "sign off"]})
    return {"items": sorted(items, key=lambda i: i["next_due"]),
            "safety": "Qualified technician supervises; toolkit never "
                      "starts, stops or adjusts machinery."}


def production_shift_plan(target_units: int, units_per_hour: float,
                          hours: float = 8) -> dict:
    """Shift production target plan (planning only)."""
    if target_units < 0 or units_per_hour <= 0 or hours <= 0:
        raise ValueError("invalid production numbers")
    capacity = units_per_hour * hours
    return {"target": target_units, "capacity": capacity,
            "feasible": capacity >= target_units,
            "needed_hours": round(target_units / units_per_hour, 2)}


def hospital_shift_handover(notes: list[str]) -> dict:
    """Structure a shift handover checklist. No patient data, ever.

    Notes must be operational (beds, supplies, equipment), never names,
    diagnoses or records. A clinician reviews and owns the handover.
    """
    return {"checklist": checklist(notes),
            "safety": "Operational notes only — no patient data. "
                      "Clinical decisions stay with qualified staff."}


def hospital_supply_check(supplies: dict, minimum: dict) -> list[dict]:
    """Flag hospital supplies below minimum stock. Orders nothing."""
    alerts = []
    for item, qty in supplies.items():
        min_qty = minimum.get(item, 0)
        if qty < min_qty:
            alerts.append({"item": item, "quantity": qty,
                           "minimum": min_qty, "missing": min_qty - qty})
    return sorted(alerts, key=lambda a: -a["missing"])


def supermarket_stock_plan(products: list[dict]) -> list[dict]:
    """Reorder plan for a supermarket. Buys nothing by itself.

    Product: {'name':..., 'stock': int, 'daily_sales': float, 'lead_days': int}
    """
    plan = []
    for prod in products:
        days_left = (prod["stock"] / prod["daily_sales"]
                     if prod.get("daily_sales") else float("inf"))
        if days_left <= prod.get("lead_days", 2):
            plan.append({"product": prod["name"], "stock": prod["stock"],
                         "days_left": round(days_left, 1),
                         "suggested_order": int(prod["daily_sales"] * 7)})
    return sorted(plan, key=lambda i: i["days_left"])


def supermarket_expiry_check(products: list[dict], within_days: int = 3,
                             today=None) -> list[dict]:
    """Flag products expiring soon (discount/donate plan, human decides)."""
    from datetime import date as _d
    today = today or _d.today()
    alerts = []
    for prod in products:
        days = (_d.fromisoformat(str(prod["expiry"])) - today).days
        if days <= within_days:
            alerts.append({"product": prod["name"], "days_to_expiry": days,
                           "suggestion": "discount or donate; human decides"})
    return sorted(alerts, key=lambda a: a["days_to_expiry"])


def service_order_plan(orders: list[dict]) -> list[dict]:
    """Order general services by urgency then arrival. Dispatches nobody.

    Order: {'id':..., 'urgency': 1-5 (1 highest), 'description':...}
    """
    return sorted(orders, key=lambda o: o.get("urgency", 3))


def queue_plan(tickets: list[str], attendants: int = 1,
               minutes_each: int = 10) -> dict:
    """Estimate queue waiting time for any service desk."""
    if attendants <= 0 or minutes_each <= 0:
        raise ValueError("attendants and minutes_each must be > 0")
    waits = [round((i // attendants) * minutes_each) for i in range(len(tickets))]
    return {"tickets": tickets, "estimated_wait_minutes": waits,
            "attendants": attendants}



# --- Suggested by other AIs (ChatGPT, Claude, Gemini, Grok, DeepSeek,
# Kimi consulted 2026-12-25; Qwen/Copilot blocked) — original code.

def redact_sensitive_data(text: str) -> dict:
    """Mask CPF, card numbers, emails, phones and tokens in text.

    A checking aid, not a guarantee: always review before sharing.
    """
    patterns = {
        "cpf": r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b",
        "email": r"[\w.+-]+@[\w-]+\.[\w.]+",
        "token": r"\b(?:sk|ghp|github_pat_|gho_|AKIA|xox[bap]-)[A-Za-z0-9_\-]{8,}\b",
        "phone": r"\+\d{1,3}[\s-]?\(?\d{2}\)?[\s-]?9?\d{4}-?\d{4}\b",
    }
    found, out = {}, text
    # Cards: only mask digit runs that pass the Luhn check, so phone
    # numbers and order ids are not mistaken for cards.
    def _luhn(digits: str) -> bool:
        total, alt = 0, False
        for ch in reversed(digits):
            d = int(ch)
            if alt:
                d = d * 2 - 9 if d * 2 > 9 else d * 2
            total += d
            alt = not alt
        return total % 10 == 0
    def _mask_card(match):
        digits = re.sub(r"\D", "", match.group(0))
        if 13 <= len(digits) <= 19 and _luhn(digits):
            found["card"] = found.get("card", 0) + 1
            return "[CARD REDACTED]"
        return match.group(0)
    out = re.sub(r"\b(?:\d[ -]?){13,19}\b", _mask_card, out)
    for kind, pat in patterns.items():
        hits = re.findall(pat, out)
        if hits:
            found[kind] = len(hits)
            out = re.sub(pat, f"[{kind.upper()} REDACTED]", out)
    return {"redacted": out, "found": found,
            "warning": "Checking aid only — review before sharing."}


def check_scam(text: str) -> dict:
    """Flag scam signals in a pasted message/link. Never opens the link."""
    low = text.lower()
    signals = []
    for word in ("urgente", "urgent", "clique agora", "click now",
                 "prêmio", "prize", "senha", "password", "pix",
                 "conta bloqueada", "account blocked", "última chance"):
        if re.search(r"\b" + re.escape(word) + r"\b", low):
            signals.append(f"urgency/pressure word: {word}")
    for short in ("bit.ly", "tinyurl", "t.co/", "encurtador"):
        if short in low:
            signals.append("shortened link hides destination")
    if re.search(r"https?://\d+\.\d+\.\d+\.\d+", low):
        signals.append("link uses raw IP address")
    if re.search(r"(paypa1|g00gle|micros0ft|amaz0n|banc0)", low):
        signals.append("look-alike brand name")
    level = "high" if len(signals) >= 3 else "medium" if signals else "low"
    return {"risk": level, "signals": signals,
            "warning": "Signals only, not proof. Never open suspicious links."}


def subscription_review(subscriptions: list[dict]) -> dict:
    """Monthly/yearly subscription cost and review candidates. Cancels nothing.

    Item: {'name':..., 'monthly': float, 'used': bool optional}
    """
    total = round(sum(s.get("monthly", 0) for s in subscriptions), 2)
    return {"monthly_total": total, "yearly_total": round(total * 12, 2),
            "review_candidates": [s["name"] for s in subscriptions
                                  if not s.get("used", True)],
            "note": "Draft only — cancelling is always your decision."}


def research_plan(topic: str) -> dict:
    """Questions and source criteria to research a topic well."""
    return {"topic": topic,
            "questions": [f"What is {topic}?", f"Who is affected by {topic}?",
                          f"What evidence exists about {topic}?",
                          f"What do critics say about {topic}?"],
            "source_criteria": ["primary sources first", "recent dates",
                                "named authors", "cross-check 2+ sources"],
            "warning": "Plan only — it does not verify facts by itself."}


def compare_texts(old: str, new: str) -> dict:
    """Summarize line differences between two document versions (local)."""
    import difflib
    diff = list(difflib.unified_diff(old.splitlines(), new.splitlines(),
                                     lineterm=""))
    added = [d[1:] for d in diff if d.startswith("+") and not d.startswith("+++")]
    removed = [d[1:] for d in diff if d.startswith("-") and not d.startswith("---")]
    return {"added": added, "removed": removed,
            "added_count": len(added), "removed_count": len(removed)}


def make_quote(items: list[dict], hours: float = 0, hourly_rate: float = 0,
               margin_percent: float = 0) -> dict:
    """Build a price quote draft. Human reviews before sending.

    Item: {'name':..., 'price': float, 'quantity': int optional}
    """
    subtotal = sum(i["price"] * i.get("quantity", 1) for i in items)
    subtotal += hours * hourly_rate
    total = round(subtotal * (1 + margin_percent / 100), 2)
    return {"items": items, "subtotal": round(subtotal, 2),
            "margin_percent": margin_percent, "total": total,
            "note": "Draft — review prices before sending."}


def schedule_conflicts(events: list[dict]) -> list[dict]:
    """Find overlapping events. Event: {'name','start':'HH:MM','end':'HH:MM'}"""
    def mins(t):
        h, m = t.split(":"); return int(h) * 60 + int(m)
    conflicts = []
    ordered = sorted(events, key=lambda e: mins(e["start"]))
    active = None  # event with the latest end so far
    for event in ordered:
        if active is not None and mins(event["start"]) < mins(active["end"]):
            conflicts.append({"first": active["name"], "second": event["name"]})
        if active is None or mins(event["end"]) > mins(active["end"]):
            active = event
    return conflicts


def flashcards(text: str, max_cards: int = 10) -> list[dict]:
    """Turn study sentences into simple question/answer cards."""
    cards = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        if " is " in sentence or " é " in sentence:
            sep = " is " if " is " in sentence else " é "
            front, back = sentence.split(sep, 1)
            cards.append({"front": f"What {sep.strip()} {front.strip()}?",
                          "back": back.strip().rstrip(".")})
        if len(cards) >= max_cards:
            break
    return cards


def decision_matrix(options: list[dict], weights: dict) -> list[dict]:
    """Rank options by weighted criteria. Option: {'name', 'scores': {...}}"""
    ranked = []
    for opt in options:
        score = sum(opt["scores"].get(k, 0) * w for k, w in weights.items())
        ranked.append({"name": opt["name"], "score": round(score, 2)})
    return sorted(ranked, key=lambda r: -r["score"])


def inventory_plan(items: list[dict]) -> dict:
    """Home/business inventory: what to reorder, what expires first.

    Item: {'name','quantity','minimum','expiry' optional}
    """
    reorder = [i["name"] for i in items if i["quantity"] < i.get("minimum", 1)]
    expiring = sorted([i for i in items if i.get("expiry")],
                      key=lambda i: i["expiry"])
    return {"reorder": reorder,
            "expiring_first": [i["name"] for i in expiring]}


# --- More audiences: health routines, school, home, work, services ------
# Plans and reminders only. Medication entries are the person's own
# schedule copied back as reminders: no dosage advice, no diagnosis,
# no patient data stored, and a qualified professional stays in charge.

def medication_reminder_plan(medicines: list[dict]) -> dict:
    """Reminder plan from the person's own schedule (name + times).

    Medicine: {'name', 'times': ['08:00', ...], 'stock_days' optional}
    Never suggests doses or changes; flags when stock may run low so
    the person can talk to their pharmacist/doctor in time.
    """
    reminders, low_stock = [], []
    for med in medicines:
        for time in sorted(med.get("times", [])):
            reminders.append({"time": time, "medicine": med["name"],
                              "note": "as prescribed by your professional"})
        if med.get("stock_days") is not None and med["stock_days"] <= 7:
            low_stock.append({"medicine": med["name"],
                              "stock_days": med["stock_days"],
                              "action": "ask pharmacist/doctor about refill"})
    reminders.sort(key=lambda r: r["time"])
    return {"reminders": reminders, "low_stock_alerts": low_stock,
            "safety": "reminders only; no dosage advice"}


def appointment_prep_plan(appointment: str, documents: list[str] | None = None,
                          questions: list[str] | None = None) -> dict:
    """Prepare for a doctor, bank, school or office appointment."""
    return {"appointment": appointment,
            "bring": documents or ["photo ID", "appointment confirmation"],
            "questions_to_ask": questions or [],
            "before": ["confirm time and address", "plan transport",
                       "arrive 15 minutes early"],
            "after": ["write down what was decided",
                      "note next steps and dates"]}


def energy_saving_plan(appliances: list[dict],
                       price_per_kwh: float | None = None) -> dict:
    """Estimate home/business energy use and where to save first.

    Appliance: {'name', 'watts', 'hours_per_day'}
    """
    rows = []
    for a in appliances:
        kwh_month = a["watts"] / 1000 * a.get("hours_per_day", 1) * 30
        row = {"name": a["name"], "kwh_per_month": round(kwh_month, 2)}
        if price_per_kwh is not None:
            row["cost_per_month"] = round(kwh_month * price_per_kwh, 2)
        rows.append(row)
    rows.sort(key=lambda r: -r["kwh_per_month"])
    return {"appliances_by_use": rows,
            "total_kwh_per_month": round(sum(r["kwh_per_month"] for r in rows), 2),
            "first_savings": [r["name"] for r in rows[:3]],
            "note": "estimate only; check your bill/meter"}


def waste_sorting_plan(items: list[str]) -> dict:
    """Sort household items into common recycling/compost/trash groups."""
    groups = {"recyclable": [], "compost": [], "trash": [], "check_local_rules": []}
    hints = {"recyclable": ("bottle", "can", "cardboard", "paper", "glass", "plastic"),
             "compost": ("banana", "apple core", "coffee grounds", "egg shell", "vegetable"),
             "trash": ("diaper", "tissue", "broken ceramic")}
    for item in items:
        low = item.lower()
        placed = "check_local_rules"
        for group, words in hints.items():
            if any(w in low for w in words):
                placed = group
                break
        groups[placed].append(item)
    groups["note"] = "local rules vary; when unsure, check your city guide"
    return groups


def event_plan(event: str, guests: int, budget: float | None = None) -> dict:
    """Simple party/event plan: quantities, checklist and budget split."""
    plan = {"event": event, "guests": guests,
            "food_kg_estimate": round(guests * 0.4, 1),
            "drinks_liters_estimate": round(guests * 0.6, 1),
            "checklist": ["venue", "invitations (draft, human sends)",
                          "food and drinks", "music", "clean-up plan"]}
    if budget is not None and guests > 0:
        plan["budget_per_guest"] = round(budget / guests, 2)
    return plan


def job_application_plan(job: str, skills: list[str],
                         requirements: list[str]) -> dict:
    """Match your skills to a job posting; drafts only, never applies."""
    mine = {s.lower() for s in skills}
    matched = [r for r in requirements if r.lower() in mine]
    missing = [r for r in requirements if r.lower() not in mine]
    return {"job": job, "matched_skills": matched,
            "gaps_to_address": missing,
            "cover_letter_outline": [
                "who you are", "matched skills with examples",
                "how you will close the gaps", "polite closing"],
            "note": "draft only; the person reviews and sends"}


def delivery_route_plan(stops: list[dict]) -> dict:
    """Order delivery/service stops by priority then distance (plan only).

    Stop: {'address', 'priority' 1=urgent.., 'km' from start optional}
    """
    ordered = sorted(stops, key=lambda s: (s.get("priority", 2),
                                           s.get("km", 0)))
    return {"route": [s["address"] for s in ordered],
            "stops": len(ordered),
            "total_km_estimate": round(sum(s.get("km", 0) for s in ordered), 1),
            "note": "plan only; driver confirms traffic and safety"}


def classroom_plan(topic: str, students: int, minutes: int = 45) -> dict:
    """Lesson plan skeleton for teachers (any subject, any age)."""
    intro = max(5, minutes // 6)
    practice = max(10, minutes // 3)
    closing = max(5, minutes // 9)
    main = max(5, minutes - intro - practice - closing)
    return {"topic": topic, "students": students,
            "segments": [{"part": "warm-up/intro", "minutes": intro},
                         {"part": "main explanation + examples", "minutes": main},
                         {"part": "practice in pairs/groups", "minutes": practice},
                         {"part": "check understanding + closing", "minutes": closing}],
            "materials": ["board/slides", "practice sheet", "exit question"]}



# --- Worldwide sectors (patterns from global automation use cases) -----

def farm_irrigation_plan(fields: list[dict]) -> list[dict]:
    """Irrigation schedule plan. Controls no pump/valve.

    Field: {'name','area_ha','liters_per_ha','last_watered'}
    """
    return [{"field": f["name"],
             "water_liters": round(f["area_ha"] * f["liters_per_ha"]),
             "last_watered": f.get("last_watered"),
             "note": "Plan only — farmer checks soil/weather first."}
            for f in fields]


def construction_safety_checklist(site: str = "") -> dict:
    """Daily construction safety checklist. Supervisor signs off."""
    return {"site": site, "checklist": checklist([
        "PPE for everyone (helmet, boots, gloves, vest)",
        "scaffolds and ladders inspected",
        "electrical tools and cables checked",
        "fall protection in place",
        "emergency exits and first aid clear",
        "weather conditions reviewed"]),
        "safety": "Checklist aid only — qualified supervisor owns safety."}


def warehouse_pick_plan(orders: list[dict]) -> list[dict]:
    """Order warehouse picking by zone to save walking. Moves nothing.

    Order: {'id','zone','items'}
    """
    return sorted(orders, key=lambda o: (o.get("zone", ""), o["id"]))


def hotel_housekeeping_plan(rooms: list[dict]) -> list[dict]:
    """Room cleaning order: checkouts first. Assigns nobody automatically.

    Room: {'number','status': 'checkout'|'stay'|'clean'}
    """
    rank = {"checkout": 0, "stay": 1, "clean": 2}
    todo = [r for r in rooms if r.get("status") != "clean"]
    return sorted(todo, key=lambda r: (rank.get(r.get("status"), 1), r["number"]))


def restaurant_shift_plan(reservations: int, tables: int,
                          staff: int) -> dict:
    """Restaurant shift capacity plan (planning only)."""
    if tables <= 0 or staff <= 0 or reservations < 0:
        raise ValueError("invalid restaurant numbers")
    return {"reservations": reservations, "tables": tables,
            "tables_per_staff": round(tables / staff, 1),
            "overbooked": reservations > tables}


def grade_tracker(grades: dict) -> dict:
    """Average grades and weakest subject. No academic decisions."""
    if not grades:
        return {"average": None, "weakest": None}
    avg = round(sum(grades.values()) / len(grades), 2)
    return {"average": avg, "weakest": min(grades, key=grades.get),
            "strongest": max(grades, key=grades.get)}


def workout_plan(days: int = 3, minutes: int = 30,
                 level: str = "beginner") -> dict:
    """Simple weekly workout structure. Not medical advice."""
    focus = ["full body", "cardio + core", "strength", "mobility"]
    return {"sessions": [{"day": i + 1, "focus": focus[i % len(focus)],
                          "minutes": minutes} for i in range(days)],
            "level": level,
            "warning": "General fitness structure — consult a professional."}


def unit_converter(value: float, from_unit: str, to_unit: str) -> float:
    """Convert common units worldwide (length, weight, temperature)."""
    factors = {("km", "mi"): 0.621371, ("mi", "km"): 1.60934,
               ("kg", "lb"): 2.20462, ("lb", "kg"): 0.453592,
               ("m", "ft"): 3.28084, ("ft", "m"): 0.3048,
               ("l", "gal"): 0.264172, ("gal", "l"): 3.78541}
    if (from_unit, to_unit) == ("c", "f"):
        return round(value * 9 / 5 + 32, 2)
    if (from_unit, to_unit) == ("f", "c"):
        return round((value - 32) * 5 / 9, 2)
    if (from_unit, to_unit) not in factors:
        raise ValueError(f"unsupported conversion {from_unit}->{to_unit}")
    return round(value * factors[(from_unit, to_unit)], 4)


def password_strength(password: str) -> dict:
    """Local password strength check. Never stores or sends it."""
    checks = {"length_12": len(password) >= 12,
              "upper": any(c.isupper() for c in password),
              "lower": any(c.islower() for c in password),
              "digit": any(c.isdigit() for c in password),
              "symbol": any(not c.isalnum() for c in password)}
    score = sum(checks.values())
    return {"score": score, "max": 5, "checks": checks,
            "label": ["weak", "weak", "fair", "good", "strong", "excellent"][score]}


def csv_summary(csv_text: str) -> dict:
    """Summarize CSV text locally: rows, columns, numeric totals."""
    import csv as _csv, io as _io
    rows = list(_csv.DictReader(_io.StringIO(csv_text)))
    totals = {}
    for row in rows:
        for key, val in row.items():
            try:
                totals[key] = totals.get(key, 0) + float(val)
            except (TypeError, ValueError):
                pass
    return {"rows": len(rows),
            "columns": list(rows[0].keys()) if rows else [],
            "numeric_totals": {k: round(v, 2) for k, v in totals.items()}}



# --- Smart robots working alone, always under human supervision -------
# Planning/supervision layer for autonomous robots (AMRs, service and
# industrial robots) in industry, hospitals, supermarkets, logistics,
# agriculture and services. This toolkit never drives motors directly:
# the robot vendor's certified safety layer (laser scanners, protective
# fields, emergency stop) stays in charge of motion. Here we assign
# jobs, plan routes/batteries, enforce zones/speed/approval rules and
# report to the human supervisor. No weapons, ever.

from dataclasses import dataclass as _dc, field as _field


@_dc
class RobotTask:
    """One autonomous job for a robot, supervised by a named human."""
    task_id: str
    kind: str                 # deliver, clean, inspect, restock, guide...
    destination: str
    supervisor: str           # human who can pause/stop/approve
    priority: int = 3         # 1 highest
    needs_approval: bool = False   # human approves before starting
    max_speed_ms: float = 1.0      # slow near people by default
    allowed_zones: list = _field(default_factory=list)


def robot_task_plan(tasks: list) -> dict:
    """Validate and order robot jobs. Refuses unsupervised work."""
    for t in tasks:
        if not t.supervisor:
            raise ValueError(f"task {t.task_id}: a human supervisor is required")
        if t.max_speed_ms > 2.0:
            raise ValueError(f"task {t.task_id}: speed above safe limit")
    ordered = sorted(tasks, key=lambda t: t.priority)
    return {"tasks": [t.task_id for t in ordered],
            "awaiting_approval": [t.task_id for t in ordered if t.needs_approval],
            "rule": "Supervisor can pause/stop any robot at any time."}


def robot_fleet_schedule(robots: list[dict], tasks: list) -> dict:
    """Assign jobs to available robots (fleet manager pattern).

    Robot: {'id','battery': 0-100,'status':'idle'|'busy'|'charging'}
    """
    available = [r for r in robots
                 if r.get("status") == "idle" and r.get("battery", 0) >= 30]
    assignments, unassigned = [], []
    for task in sorted(tasks, key=lambda t: t.priority):
        if available:
            robot = available.pop(0)
            assignments.append({"robot": robot["id"], "task": task.task_id,
                                "supervisor": task.supervisor})
        else:
            unassigned.append(task.task_id)
    return {"assignments": assignments, "unassigned": unassigned,
            "note": "Low-battery/busy robots are never assigned."}


def robot_battery_plan(robots: list[dict], low: int = 30) -> dict:
    """Which robots should go charge, and in what order."""
    charging = sorted([r for r in robots if r.get("battery", 100) < low],
                      key=lambda r: r["battery"])
    return {"send_to_charge": [r["id"] for r in charging],
            "working": [r["id"] for r in robots if r.get("battery", 100) >= low]}


def robot_safety_check(robot: dict, zone: str, people_nearby: bool,
                       speed_ms: float) -> dict:
    """Supervision rules check before/during a robot job.

    Robot: {'id','allowed_zones':[...],'sensors_ok':bool,'estop_ok':bool}
    """
    problems = []
    if zone not in robot.get("allowed_zones", []):
        problems.append("zone not allowed (geofence)")
    if not robot.get("sensors_ok", False):
        problems.append("safety sensors not OK")
    if not robot.get("estop_ok", False):
        problems.append("emergency stop not OK")
    limit = 0.5 if people_nearby else 1.0
    if speed_ms > limit:
        problems.append(f"speed {speed_ms} above limit {limit} m/s")
    return {"robot": robot["id"], "allowed": not problems,
            "problems": problems,
            "action": "proceed" if not problems else "stop and call supervisor"}


def human_approval_gate(task, approved_by: str | None = None) -> dict:
    """Critical jobs wait for explicit human approval."""
    if task.needs_approval and approved_by != task.supervisor:
        return {"task": task.task_id, "state": "waiting_approval",
                "waiting_for": task.supervisor}
    return {"task": task.task_id, "state": "approved",
            "approved_by": approved_by or "not required"}


def robot_path_plan(grid: list[str], start: tuple, goal: tuple) -> dict:
    """Shortest safe route on a map grid ('#' = blocked). A* search.

    The robot's certified navigation still owns real motion; this is
    the planning layer a supervisor can preview and approve.
    """
    import heapq
    rows, cols = len(grid), len(grid[0]) if grid else 0
    def free(cell):
        r, c = cell
        return 0 <= r < rows and 0 <= c < cols and grid[r][c] != "#"
    if not free(start) or not free(goal):
        return {"path": [], "found": False}
    open_heap = [(0, start)]
    came, cost = {start: None}, {start: 0}
    while open_heap:
        _, cell = heapq.heappop(open_heap)
        if cell == goal:
            break
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cell[0] + dr, cell[1] + dc)
            if free(nxt) and cost.get(nxt, 1e9) > cost[cell] + 1:
                cost[nxt] = cost[cell] + 1
                came[nxt] = cell
                dist = abs(nxt[0] - goal[0]) + abs(nxt[1] - goal[1])
                heapq.heappush(open_heap, (cost[nxt] + dist, nxt))
    if goal not in came:
        return {"path": [], "found": False}
    path, cell = [], goal
    while cell is not None:
        path.append(cell); cell = came[cell]
    return {"path": list(reversed(path)), "found": True,
            "steps": len(path) - 1}


def robot_incident_log(events: list[dict]) -> dict:
    """Summarize robot incidents for the supervisor. Hides nothing.

    Event: {'robot','kind','detail'} kind: stop|blocked|near_miss|error|done
    """
    summary = {}
    for e in events:
        summary[e["kind"]] = summary.get(e["kind"], 0) + 1
    return {"summary": summary,
            "needs_human": [e for e in events
                            if e["kind"] in ("near_miss", "error", "blocked")]}


def robot_shift_report(assignments: list[dict], events: list[dict]) -> dict:
    """End-of-shift report a human supervisor reviews and signs."""
    log = robot_incident_log(events)
    return {"jobs_assigned": len(assignments),
            "events": log["summary"],
            "needs_human_review": len(log["needs_human"]),
            "rule": "Supervisor reviews and signs before next shift."}



# --- Everyday life, continued -------------------------------------------

def emergency_kit_checklist(people: int = 1, days: int = 3) -> dict:
    """Emergency kit quantities (water/food planning aid)."""
    return {"water_liters": people * days * 3,
            "checklist": checklist([
                "water and non-perishable food", "flashlight and batteries",
                "first aid kit", "copies of documents", "phone charger/power bank",
                "medications people already use", "cash in small bills"])}


def water_intake_plan(weight_kg: float) -> dict:
    """General hydration estimate. Not medical advice."""
    if weight_kg <= 0:
        raise ValueError("weight must be > 0")
    return {"liters_per_day": round(weight_kg * 0.035, 2),
            "warning": "General estimate — follow your clinician's guidance."}


def sleep_schedule_plan(wake_time: str, hours: float = 8) -> dict:
    """Bedtime from wake time (HH:MM)."""
    h, m = map(int, wake_time.split(":"))
    total = (h * 60 + m - int(hours * 60)) % (24 * 60)
    return {"wake": wake_time, "sleep_hours": hours,
            "bedtime": f"{total // 60:02d}:{total % 60:02d}"}


def plant_disease_log(observations: list[dict]) -> dict:
    """Track plant symptoms over time. No diagnosis."""
    return {"entries": len(observations),
            "symptoms": sorted({o.get("symptom", "") for o in observations}),
            "note": "Log only — confirm treatment with a specialist."}


def vehicle_maintenance_plan(km_now: int, last_service_km: int,
                             every_km: int = 10000) -> dict:
    """Next vehicle service by mileage."""
    due = last_service_km + every_km
    return {"next_service_km": due, "km_remaining": due - km_now,
            "overdue": km_now >= due}


def home_cleaning_rotation(rooms: list[str], people: list[str]) -> dict:
    """Rotate cleaning rooms among people fairly."""
    if not people:
        raise ValueError("need at least one person")
    return {person: [r for i, r in enumerate(rooms)
                     if i % len(people) == idx]
            for idx, person in enumerate(people)}


def study_revision_plan(topics: list[str]) -> list[dict]:
    """Spaced revision schedule (1, 3, 7, 14 days)."""
    return [{"topic": t, "review_after_days": [1, 3, 7, 14]} for t in topics]


def invoice_due_plan(invoices: list[dict], today=None) -> dict:
    """Invoices due soon/overdue. Pays nothing.

    Invoice: {'name','amount','due':'YYYY-MM-DD'}
    """
    from datetime import date as _d
    today = today or _d.today()
    overdue, soon = [], []
    for inv in invoices:
        days = (_d.fromisoformat(str(inv["due"])) - today).days
        if days < 0:
            overdue.append(inv["name"])
        elif days <= 7:
            soon.append(inv["name"])
    return {"overdue": overdue, "due_within_7_days": soon,
            "total_open": round(sum(i["amount"] for i in invoices), 2)}


def donation_plan(items: list[dict]) -> dict:
    """Sort items to donate/keep/recycle. Discards nothing."""
    groups = {"donate": [], "keep": [], "recycle": []}
    for item in items:
        groups[item.get("decision", "keep")].append(item["name"])
    return groups


def accessibility_check(html: str) -> dict:
    """Basic accessibility problems in HTML (checking aid)."""
    problems = []
    if "<img" in html and "alt=" not in html:
        problems.append("image without alt text")
    if "<html" in html and "lang=" not in html:
        problems.append("missing lang attribute")
    if html.count("<h1") > 1:
        problems.append("multiple h1 headings")
    return {"problems": problems,
            "warning": "Basic check only — not a compliance certification."}


# --- Opt-in automatic actions ---------------------------------------------
# Buying, paying, sending and deleting are OFF by default. The owner of
# the automation turns each switch on explicitly, can set a maximum
# amount per action and a confirmation threshold, and every attempt is
# written to an audit log. The toolkit itself has no bank/store/message
# integration: the owner supplies the handler that performs the action
# in their own system, and it only runs when permission allows.

ACTION_KINDS = ("purchase", "payment", "send", "delete")


@dataclass
class ActionPermissions:
    """Owner-controlled switches for automatic actions. All off by default."""
    allow_purchases: bool = False
    allow_payments: bool = False
    allow_sending: bool = False
    allow_deleting: bool = False
    max_amount: float | None = None          # per purchase/payment
    confirm_above: float | None = None       # ask again above this amount
    audit_log: list = field(default_factory=list)

    def allows(self, kind: str) -> bool:
        # Fail closed: only a real True enables an action. Strings like
        # "false" from JSON/env must never switch anything on.
        value = {
            "purchase": self.allow_purchases,
            "payment": self.allow_payments,
            "send": self.allow_sending,
            "delete": self.allow_deleting,
        }[kind]
        return value is True


def perform_action(kind: str, description: str, handler,
                   permissions: ActionPermissions,
                   amount: float | None = None,
                   confirmed: bool = False,
                   idempotency_key: str | None = None,
                   dry_run: bool = False) -> dict:
    """Run an automatic action only if the owner enabled that switch.

    Returns {'status': 'executed'|'blocked'|'needs_confirmation', ...}.
    Blocked or unconfirmed actions never call the handler. Every attempt
    is appended to permissions.audit_log.
    """
    if kind not in ACTION_KINDS:
        raise ValueError(f"kind must be one of {ACTION_KINDS}")
    import math as _math
    from decimal import Decimal as _Dec
    if amount is not None:
        if isinstance(amount, bool) or not isinstance(amount, (int, float, _Dec)):
            raise ValueError("amount must be a number")
        if not _math.isfinite(float(amount)) or float(amount) < 0:
            raise ValueError("amount must be finite and >= 0")
    for _limit in (permissions.max_amount, permissions.confirm_above):
        if _limit is not None and (isinstance(_limit, bool)
                                   or not _math.isfinite(float(_limit))):
            raise ValueError("owner limits must be finite numbers")

    def record(status, reason=""):
        entry = {"kind": kind, "description": description,
                 "amount": amount, "status": status, "reason": reason,
                 "idempotency_key": idempotency_key}
        permissions.audit_log.append(entry)
        return entry

    if idempotency_key is not None:
        for past in permissions.audit_log:
            if (past.get("idempotency_key") == idempotency_key
                    and past.get("status") == "executed"):
                return {**past, "status": "duplicate",
                        "reason": "already executed; handler not called again"}
    if dry_run:
        return record("dry_run", "simulated; handler not called")

    if not permissions.allows(kind):
        return record("blocked", f"{kind} is switched off by the owner")
    if kind in ("purchase", "payment") and amount is None and (
            permissions.max_amount is not None
            or permissions.confirm_above is not None):
        # A limit the owner set must not be bypassed by omitting the amount.
        return record("needs_confirmation",
                      "amount unknown while the owner set a limit; "
                      "confirm the amount first")
    if amount is not None and permissions.max_amount is not None \
            and amount > permissions.max_amount:
        return record("blocked",
                      f"amount {amount} above owner limit {permissions.max_amount}")
    if amount is not None and permissions.confirm_above is not None \
            and amount > permissions.confirm_above and not confirmed:
        return record("needs_confirmation",
                      f"amount {amount} above confirmation threshold "
                      f"{permissions.confirm_above}")
    try:
        result = handler()
    except Exception as exc:  # audit the failure, never hide it
        return record("failed", f"{type(exc).__name__}: {exc}")
    entry = record("executed")
    entry["result"] = result
    return entry



# --- Safety foundation (consensus of 7 AIs, 2026-12-25) ----------------

class ApprovalBox:
    """Persistent approval queue: critical actions wait for the owner.

    Requests expire; approving shows exactly what will happen.
    """
    def __init__(self):
        self._pending: dict[str, dict] = {}
        self._counter = 0

    def request(self, kind: str, description: str, amount=None,
                expires_at: float | None = None) -> str:
        self._counter += 1
        request_id = f"req-{self._counter}"
        self._pending[request_id] = {
            "id": request_id, "kind": kind, "description": description,
            "amount": amount, "expires_at": expires_at, "state": "pending"}
        return request_id

    def pending(self, now: float | None = None) -> list[dict]:
        import time as _t
        now = _t.time() if now is None else now
        return [r for r in self._pending.values()
                if r["state"] == "pending"
                and (r["expires_at"] is None or r["expires_at"] > now)]

    def decide(self, request_id: str, approved: bool,
               now: float | None = None) -> dict:
        import time as _t
        now = _t.time() if now is None else now
        req = self._pending[request_id]
        if req["expires_at"] is not None and req["expires_at"] <= now:
            req["state"] = "expired"
        elif req["state"] == "pending":
            req["state"] = "approved" if approved else "rejected"
        return req


def audit_hash_chain(entries: list[dict]) -> list[dict]:
    """Append-only audit: each entry hashes the previous one.

    Tampering with an old entry breaks every later hash.
    """
    import hashlib as _h, json as _j
    chained, previous = [], "genesis"
    for entry in entries:
        safe = {k: v for k, v in entry.items() if k != "hash"}
        digest = _h.sha256(
            (previous + _j.dumps(safe, sort_keys=True, default=str))
            .encode()).hexdigest()
        chained.append({**safe, "prev_hash": previous, "hash": digest})
        previous = digest
    return chained


def verify_audit_chain(chained: list[dict]) -> bool:
    """True only if the whole hash chain is intact."""
    import hashlib as _h, json as _j
    previous = "genesis"
    for entry in chained:
        if entry.get("prev_hash") != previous:
            return False
        safe = {k: v for k, v in entry.items()
                if k not in ("hash", "prev_hash")}
        digest = _h.sha256(
            (previous + _j.dumps(safe, sort_keys=True, default=str))
            .encode()).hexdigest()
        if digest != entry.get("hash"):
            return False
        previous = digest
    return True


def heartbeat_check(last_seen: float, now: float,
                    max_silence_seconds: float = 300) -> dict:
    """Dead-man's switch: silence means stop and call a human."""
    silence = now - last_seen
    return {"alive": silence <= max_silence_seconds,
            "silence_seconds": silence,
            "action": "continue" if silence <= max_silence_seconds
                      else "stop and call supervisor"}


def circuit_breaker(failures: int, limit: int = 3) -> dict:
    """Stop after repeated failures instead of retrying forever."""
    return {"open": failures >= limit, "failures": failures, "limit": limit,
            "action": "stop and call supervisor" if failures >= limit
                      else "continue"}


# --- Open recipe registry -------------------------------------------------
# Anyone can add a general-purpose automation without editing this file:
# register_recipe("water_plants", fn, category="real-life",
#                 description="Plan a watering routine")
# Categories keep the project's two worlds visible: the internet and
# everyday real life. Recipes still only plan/draft/check: the human
# approves anything that spends, sends, deletes or runs commands.


# --- v0.18.0: retail, public services, small business and community ---
# Plans/checklists only. Nothing is bought, booked, sent or charged;
# a person reviews and does the real-world step.

def retail_price_check(items: list[dict]) -> dict:
    """Retail: flag shelf prices that differ from the system price.

    Item: {'name':..., 'shelf_price': float, 'system_price': float}.
    Staff verify in person; this never changes any price.
    """
    import math
    mismatches = []
    for it in items:
        shelf, system = it.get("shelf_price"), it.get("system_price")
        for v in (shelf, system):
            if isinstance(v, bool) or not isinstance(v, (int, float)) \
                    or not math.isfinite(v) or v < 0:
                raise ValueError("prices must be finite numbers >= 0")
        if round(float(shelf), 2) != round(float(system), 2):
            mismatches.append({"name": it.get("name", ""),
                               "shelf_price": float(shelf),
                               "system_price": float(system),
                               "difference": round(float(shelf) - float(system), 2)})
    return {"checked": len(items), "mismatches": mismatches,
            "action": "Staff verify each mismatch in person before "
                      "changing any price tag or system entry."}


def public_service_plan(service: str, documents: list[str],
                        deadline: str | None = None) -> dict:
    """Public services: prepare for an appointment/application.

    Draft checklist only — books nothing, submits nothing, and never
    asks for document numbers or passwords.
    """
    steps = [f"Gather: {d}" for d in documents]
    steps += ["Check opening hours and whether booking is required",
              "Bring originals plus one copy of each document",
              "Arrive 15 minutes early",
              "Ask for a protocol/receipt number and keep it"]
    return {"service": service, "deadline": deadline, "steps": steps,
            "safety": "Never share document numbers or passwords with "
                      "this toolkit; only show documents to the "
                      "official service in person or on its official site."}


def small_business_cashflow_plan(entries: list[dict],
                                starting_balance: float = 0) -> dict:
    """Small business: projected balance from expected in/out entries.

    Entry: {'label':..., 'amount': float (+in/-out), 'date': 'YYYY-MM-DD'}.
    Projection only — moves no money and pays nothing.
    """
    import math
    if isinstance(starting_balance, bool) or \
            not isinstance(starting_balance, (int, float)) or \
            not math.isfinite(starting_balance):
        raise ValueError("starting_balance must be a finite number")
    balance = float(starting_balance)
    timeline, lowest = [], balance
    for e in sorted(entries, key=lambda x: str(x.get("date", ""))):
        amt = e.get("amount")
        if isinstance(amt, bool) or not isinstance(amt, (int, float)) \
                or not math.isfinite(amt):
            raise ValueError("amounts must be finite numbers")
        balance = round(balance + float(amt), 2)
        lowest = min(lowest, balance)
        timeline.append({"date": e.get("date"), "label": e.get("label", ""),
                         "amount": float(amt), "balance_after": balance})
    return {"timeline": timeline, "final_balance": balance,
            "lowest_balance": lowest, "goes_negative": lowest < 0,
            "note": "Projection from your own estimates; the owner "
                    "decides and makes every payment."}


def volunteer_shift_plan(volunteers: list[str], shifts: list[str],
                         per_shift: int = 1) -> dict:
    """Community: fair round-robin volunteer shift assignment plan."""
    if per_shift < 1:
        raise ValueError("per_shift must be >= 1")
    if not volunteers:
        return {"assignments": {s: [] for s in shifts},
                "unfilled": list(shifts)}
    assignments, idx = {}, 0
    for shift in shifts:
        team = [volunteers[(idx + i) % len(volunteers)]
                for i in range(min(per_shift, len(volunteers)))]
        idx += per_shift
        assignments[shift] = team
    return {"assignments": assignments, "unfilled": [],
            "note": "Draft plan — confirm availability with each "
                    "volunteer before publishing."}


def lost_and_found_plan(item: str, last_seen: str,
                        places: list[str]) -> dict:
    """Everyday: ordered search checklist for a lost item.

    Suggests where to ask; posts nothing and shares no personal data.
    """
    steps = [f"Retrace your steps from: {last_seen}",
             "Check bags, pockets and vehicle",
             "Ask at the front desk / lost-and-found of each place"]
    steps += [f"Contact: {p}" for p in places]
    steps += ["Write a short description (color, size, marks) to share",
              "Do not publish document numbers or home address in posts"]
    return {"item": item, "steps": steps}


def school_meal_plan(students: int, days: int,
                     grams_per_student: float = 350) -> dict:
    """Education: canteen quantity estimate (planning only).

    A nutrition professional / school decides the actual menu; this
    only estimates total quantity so nothing runs short or is wasted.
    """
    if students < 0 or days < 0 or grams_per_student <= 0:
        raise ValueError("invalid meal numbers")
    total_kg = round(students * days * grams_per_student / 1000, 2)
    return {"students": students, "days": days,
            "total_food_kg": total_kg,
            "per_day_kg": round(total_kg / days, 2) if days else 0,
            "safety": "Quantity estimate only; menu and nutrition "
                      "stay with qualified school staff."}


RECIPE_CATEGORIES = ("internet", "real-life", "both")

_RECIPES: dict[str, dict] = {}


def register_recipe(name: str, fn, category: str = "both",
                    description: str = "") -> dict:
    """Register a community automation recipe under a unique name."""
    if not name or not name.replace("_", "").isalnum():
        raise ValueError("recipe name must be letters, digits or underscores")
    if category not in RECIPE_CATEGORIES:
        raise ValueError(f"category must be one of {RECIPE_CATEGORIES}")
    if not callable(fn):
        raise ValueError("recipe must be callable")
    if name in _RECIPES:
        raise ValueError(f"recipe already registered: {name}")
    entry = {"name": name, "category": category,
             "description": description, "fn": fn}
    _RECIPES[name] = entry
    return {k: entry[k] for k in ("name", "category", "description")}


def list_recipes(category: str | None = None) -> list[dict]:
    """List registered recipes, optionally only one category."""
    if category is not None and category not in RECIPE_CATEGORIES:
        raise ValueError(f"category must be one of {RECIPE_CATEGORIES}")
    return [
        {k: e[k] for k in ("name", "category", "description")}
        for e in _RECIPES.values()
        if category is None or e["category"] in (category, "both")
    ]


def run_recipe(name: str, *args, **kwargs):
    """Run a registered recipe by name (plans/drafts only, by design)."""
    if name not in _RECIPES:
        raise KeyError(f"unknown recipe: {name}")
    return _RECIPES[name]["fn"](*args, **kwargs)


for _name, _fn, _cat, _desc in [
    ("plan_tasks", plan_tasks, "both", "Fit tasks into the time you have"),
    ("parse_reminder", parse_reminder, "both", "Turn a phrase into a reminder time"),
    ("organize_files_plan", organize_files_plan, "real-life", "Plan file organization, move nothing"),
    ("summarize_text", summarize_text, "both", "Offline summary of any text"),
    ("extract_action_items", extract_action_items, "both", "Pull TODOs out of notes"),
    ("content_changed", content_changed, "internet", "Detect changes in watched pages/text"),
    ("daily_briefing", daily_briefing, "both", "Morning briefing from tasks and notes"),
    ("study_plan", study_plan, "real-life", "Study topics with spaced review"),
    ("small_business_day", small_business_day, "real-life", "Orders, follow-ups, closing checklist"),
    ("content_week", content_week, "internet", "Content ideas into a weekly plan"),
    ("inbox_triage", inbox_triage, "internet", "Classify messages, never send"),
    ("price_watch", price_watch, "internet", "Price drop/target check, never buy"),
    ("home_routine", home_routine, "real-life", "Home cleaning/organizing round plan"),
    ("grocery_plan", grocery_plan, "real-life", "Shopping list organizer with budget note"),
    ("bill_reminders", bill_reminders, "real-life", "Bills sorted by due date, pays nothing"),
    ("travel_checklist", travel_checklist, "real-life", "Trip packing/prep checklist"),
    ("habit_plan", habit_plan, "real-life", "Gentle daily habit plan"),
    ("budget_plan", budget_plan, "real-life", "Monthly budget summary, moves no money"),
    ("web_watch_plan", web_watch_plan, "internet", "Polite page-watching plan"),
    ("backup_plan", backup_plan, "both", "Backup plan for important files"),
    ("industrial_maintenance_plan", industrial_maintenance_plan, "real-life", "Industry: preventive maintenance plan, controls no machine"),
    ("production_shift_plan", production_shift_plan, "real-life", "Industry: shift production target plan"),
    ("hospital_shift_handover", hospital_shift_handover, "real-life", "Hospital: shift handover checklist, no patient data"),
    ("hospital_supply_check", hospital_supply_check, "real-life", "Hospital: supplies below minimum alert"),
    ("supermarket_stock_plan", supermarket_stock_plan, "real-life", "Supermarket: reorder plan"),
    ("supermarket_expiry_check", supermarket_expiry_check, "real-life", "Supermarket: expiry alerts"),
    ("service_order_plan", service_order_plan, "both", "General services: orders by urgency"),
    ("queue_plan", queue_plan, "both", "Service desk queue wait estimate"),
    ("redact_sensitive_data", redact_sensitive_data, "internet", "Mask CPF/card/email/token in text (AI-suggested)"),
    ("check_scam", check_scam, "internet", "Scam signals in a message/link, never opens it (AI-suggested)"),
    ("subscription_review", subscription_review, "both", "Subscription costs and review candidates (AI-suggested)"),
    ("research_plan", research_plan, "internet", "Research questions and source criteria (AI-suggested)"),
    ("compare_texts", compare_texts, "both", "Differences between document versions (AI-suggested)"),
    ("make_quote", make_quote, "real-life", "Price quote draft for services (AI-suggested)"),
    ("schedule_conflicts", schedule_conflicts, "both", "Overlapping events finder (AI-suggested)"),
    ("flashcards", flashcards, "real-life", "Study flashcards from text (AI-suggested)"),
    ("decision_matrix", decision_matrix, "both", "Weighted decision ranking (AI-suggested)"),
    ("inventory_plan", inventory_plan, "both", "Inventory reorder/expiry plan (AI-suggested)"),
    ("farm_irrigation_plan", farm_irrigation_plan, "real-life", "Agriculture: irrigation schedule plan"),
    ("construction_safety_checklist", construction_safety_checklist, "real-life", "Construction: daily safety checklist"),
    ("warehouse_pick_plan", warehouse_pick_plan, "real-life", "Logistics: warehouse picking by zone"),
    ("hotel_housekeeping_plan", hotel_housekeeping_plan, "real-life", "Hospitality: room cleaning order"),
    ("restaurant_shift_plan", restaurant_shift_plan, "real-life", "Restaurant shift capacity plan"),
    ("grade_tracker", grade_tracker, "real-life", "Education: grade average and weakest subject"),
    ("workout_plan", workout_plan, "real-life", "Fitness weekly structure"),
    ("unit_converter", unit_converter, "both", "Worldwide unit conversion"),
    ("password_strength", password_strength, "internet", "Local password strength check"),
    ("csv_summary", csv_summary, "both", "Local CSV summary and totals"),
    ("robot_task_plan", robot_task_plan, "both", "Robots: supervised autonomous job plan"),
    ("robot_fleet_schedule", robot_fleet_schedule, "both", "Robots: fleet job assignment"),
    ("robot_battery_plan", robot_battery_plan, "both", "Robots: charging plan"),
    ("robot_safety_check", robot_safety_check, "both", "Robots: zone/sensor/speed safety check"),
    ("human_approval_gate", human_approval_gate, "both", "Robots: critical jobs wait for human approval"),
    ("robot_path_plan", robot_path_plan, "both", "Robots: route planning on a map"),
    ("robot_incident_log", robot_incident_log, "both", "Robots: incident summary for supervisor"),
    ("robot_shift_report", robot_shift_report, "both", "Robots: end-of-shift supervisor report"),
    ("emergency_kit_checklist", emergency_kit_checklist, "real-life", "Emergency kit quantities and checklist"),
    ("water_intake_plan", water_intake_plan, "real-life", "Hydration estimate"),
    ("sleep_schedule_plan", sleep_schedule_plan, "real-life", "Bedtime from wake time"),
    ("plant_disease_log", plant_disease_log, "real-life", "Plant symptom log"),
    ("vehicle_maintenance_plan", vehicle_maintenance_plan, "real-life", "Vehicle service by mileage"),
    ("home_cleaning_rotation", home_cleaning_rotation, "real-life", "Fair cleaning rotation"),
    ("study_revision_plan", study_revision_plan, "real-life", "Spaced revision schedule"),
    ("invoice_due_plan", invoice_due_plan, "both", "Invoices due soon/overdue"),
    ("donation_plan", donation_plan, "real-life", "Donate/keep/recycle sorting"),
    ("accessibility_check", accessibility_check, "internet", "Basic HTML accessibility check"),
    ("evaluate_rules", evaluate_rules, "both", "If-this-then-that rules plan"),
    ("workflow_plan", workflow_plan, "both", "Multi-step workflow with filters/branches"),
    ("format_value", format_value, "both", "Clean text, numbers and dates"),
    ("clean_records", clean_records, "internet", "Data cleaning and dedupe"),
    ("schedule_plan", schedule_plan, "both", "Recurring schedule plan"),
    ("smart_home_scene", smart_home_scene, "real-life", "Smart-home scene plan"),
    ("form_to_rows", form_to_rows, "internet", "Form submissions to spreadsheet rows"),
    ("notification_plan", notification_plan, "both", "Notification plan, sends nothing"),
    ("split_expense", split_expense, "real-life", "Split a bill evenly"),
    ("pomodoro_plan", pomodoro_plan, "real-life", "Focus/rest cycles"),
    ("meeting_agenda", meeting_agenda, "real-life", "Meeting agenda with time per item"),
    ("rename_plan", rename_plan, "both", "Batch file rename plan"),
    ("link_list_plan", link_list_plan, "internet", "Clean a link list, fetch nothing"),
    ("message_drafts_plan", message_drafts_plan, "internet", "Personalized message drafts, send nothing"),
    ("plant_watering_plan", plant_watering_plan, "real-life", "Plant watering routine plan"),
    ("pet_care_plan", pet_care_plan, "real-life", "Daily pet-care checklist plan"),
    ("document_expiry_plan", document_expiry_plan, "both", "Warn before documents expire"),
    ("medication_reminder_plan", medication_reminder_plan, "real-life", "Own-schedule medicine reminders, no dosage advice"),
    ("appointment_prep_plan", appointment_prep_plan, "both", "Prepare documents/questions for an appointment"),
    ("energy_saving_plan", energy_saving_plan, "real-life", "Estimate energy use and first savings"),
    ("waste_sorting_plan", waste_sorting_plan, "real-life", "Sort items: recyclable/compost/trash"),
    ("event_plan", event_plan, "real-life", "Event quantities, checklist and budget per guest"),
    ("job_application_plan", job_application_plan, "internet", "Skill match + cover-letter outline, draft only"),
    ("delivery_route_plan", delivery_route_plan, "real-life", "Delivery/service stops ordered, plan only"),
    ("classroom_plan", classroom_plan, "real-life", "Lesson plan skeleton for teachers"),
    ("retail_price_check", retail_price_check, "real-life", "Retail: shelf vs system price mismatches"),
    ("public_service_plan", public_service_plan, "both", "Public services: appointment/document checklist"),
    ("small_business_cashflow_plan", small_business_cashflow_plan, "real-life", "Small business: cashflow projection, moves no money"),
    ("volunteer_shift_plan", volunteer_shift_plan, "real-life", "Community: fair volunteer shift plan"),
    ("lost_and_found_plan", lost_and_found_plan, "both", "Everyday: lost item search checklist"),
    ("school_meal_plan", school_meal_plan, "real-life", "Education: canteen quantity estimate"),
]:
    register_recipe(_name, _fn, category=_cat, description=_desc)
del _name, _fn, _cat, _desc



def export_manifest() -> dict:
    """Machine-readable manifest for AI assistants and companies.

    An AI assistant (or any app) can read this to discover every recipe,
    its category and the permission model, then offer automations to its
    users with the owner's switches respected.
    """
    return {
        "name": "ai-automation-toolkit",
        "version": __version__,
        "license": "MIT",
        "purpose": "General-purpose automation for everyone, on the "
                   "internet and in everyday real life.",
        "categories": list(RECIPE_CATEGORIES),
        "sectors": list(SECTORS),
        "recipes": list_recipes(),
        "permissions": {
            "model": "opt-in switches, all off by default",
            "actions": list(ACTION_KINDS),
            "controls": ["per-action switch", "max_amount",
                         "confirm_above", "audit_log"],
        },
        "integration": {
            "dependencies": "none (Python 3.10+ standard library)",
            "network_calls_in_core": False,
            "outputs": "plain dicts/strings (JSON-friendly)",
        },
    }
