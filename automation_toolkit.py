"""ai-automation-toolkit: safe, practical automation helpers for everyday life.

Design principles:
- Human in control: helpers plan, draft and check; they never spend money,
  send messages, delete files or run arbitrary commands on their own.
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

__version__ = "0.4.0"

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
