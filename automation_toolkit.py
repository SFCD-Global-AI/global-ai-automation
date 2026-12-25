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

__version__ = "0.8.0"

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
        return {
            "purchase": self.allow_purchases,
            "payment": self.allow_payments,
            "send": self.allow_sending,
            "delete": self.allow_deleting,
        }[kind]


def perform_action(kind: str, description: str, handler,
                   permissions: ActionPermissions,
                   amount: float | None = None,
                   confirmed: bool = False) -> dict:
    """Run an automatic action only if the owner enabled that switch.

    Returns {'status': 'executed'|'blocked'|'needs_confirmation', ...}.
    Blocked or unconfirmed actions never call the handler. Every attempt
    is appended to permissions.audit_log.
    """
    if kind not in ACTION_KINDS:
        raise ValueError(f"kind must be one of {ACTION_KINDS}")
    if amount is not None and amount < 0:
        raise ValueError("amount must be >= 0")

    def record(status, reason=""):
        entry = {"kind": kind, "description": description,
                 "amount": amount, "status": status, "reason": reason}
        permissions.audit_log.append(entry)
        return entry

    if not permissions.allows(kind):
        return record("blocked", f"{kind} is switched off by the owner")
    if amount is not None and permissions.max_amount is not None \
            and amount > permissions.max_amount:
        return record("blocked",
                      f"amount {amount} above owner limit {permissions.max_amount}")
    if amount is not None and permissions.confirm_above is not None \
            and amount > permissions.confirm_above and not confirmed:
        return record("needs_confirmation",
                      f"amount {amount} above confirmation threshold "
                      f"{permissions.confirm_above}")
    result = handler()
    entry = record("executed")
    entry["result"] = result
    return entry


# --- Open recipe registry -------------------------------------------------
# Anyone can add a general-purpose automation without editing this file:
# register_recipe("water_plants", fn, category="real-life",
#                 description="Plan a watering routine")
# Categories keep the project's two worlds visible: the internet and
# everyday real life. Recipes still only plan/draft/check: the human
# approves anything that spends, sends, deletes or runs commands.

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
