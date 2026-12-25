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

__version__ = "0.1.0"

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


_REMINDER_RE = re.compile(
    r"^(?P<what>.+?)\s+(?:in|em)\s+(?P<amount>\d+)\s*(?P<unit>min|minutes?|minutos?|h|hours?|horas?|d|days?|dias?)$",
    re.IGNORECASE,
)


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
    if unit.startswith(("min",)):
        delta = timedelta(minutes=amount)
    elif unit.startswith(("h",)):
        delta = timedelta(hours=amount)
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
    r"^(?:[-*]\s*)?(?:todo|to do|action|ação|fazer|lembrar de|remember to)\s*[:\-]?\s*(.+)$",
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
