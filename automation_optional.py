"""Optional local implementations for formerly partial AI features.

Everything here is local, deterministic and dependency-free.  It does not
call a network, execute untrusted code, command a device or pretend to be a
large model.  Provider models/connectors remain optional adapters outside
the core, gated by consent, limits, dry-run and audit.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


def _text(value) -> str:
    return str(value or "").strip()


class OwnerMemoryStore:
    """Alias-only local memory with provenance and forget controls."""

    def __init__(self):
        self.items = []

    def remember(self, text: str, source: str, consent: bool = False) -> dict:
        if consent is not True or not _text(text) or not _text(source):
            return {"ok": False, "escalate": True,
                    "problems": ["consent, text and source required"]}
        item = {"id": hashlib.sha256((source+"\0"+text).encode()).hexdigest()[:12],
                "text": text, "source": source}
        if item not in self.items:
            self.items.append(item)
        return {"ok": True, "escalate": False, "item": item}

    def search(self, query: str) -> dict:
        words = set(re.findall(r"\w+", _text(query).lower()))
        found = [item for item in self.items
                 if words & set(re.findall(r"\w+", item["text"].lower()))]
        return {"ok": True, "escalate": False, "found": found}

    def forget(self, item_id: str) -> dict:
        before = len(self.items)
        self.items = [item for item in self.items if item["id"] != item_id]
        return {"ok": len(self.items) < before, "escalate": len(self.items) == before,
                "remaining": len(self.items)}


def private_file_search_plan(files, query: str, consent: bool = False) -> dict:
    """Search owner-supplied text snippets locally with citations."""
    if consent is not True:
        return {"ok": False, "escalate": True, "problems": ["owner consent required"],
                "found": []}
    words = set(re.findall(r"\w+", _text(query).lower()))
    found = []
    for entry in files or []:
        if not isinstance(entry, dict):
            continue
        text = _text(entry.get("text"))
        if words & set(re.findall(r"\w+", text.lower())):
            found.append({"name": entry.get("name", "owner file"),
                          "excerpt": text[:240],
                          "citation": entry.get("name", "owner file")})
    return {"ok": True, "escalate": False, "found": found,
            "rule": "local search only; cite owner files; never upload by default"}


def workflow_builder_plan(steps) -> dict:
    """Validate a visual/no-code workflow as data; dry-run only."""
    steps = steps if isinstance(steps, list) else []
    problems = []
    names = []
    for step in steps:
        if not isinstance(step, dict) or not _text(step.get("name")):
            problems.append("every step needs a name")
            continue
        name = step["name"].strip() if isinstance(step["name"], str) else ""
        if not name:
            problems.append("every step needs a name"); continue
        names.append(name)
        if "dangerous" in step and not isinstance(step.get("dangerous"), bool):
            problems.append(f"dangerous flag for {name} must be boolean")
        if step.get("dangerous") is True and step.get("confirmation") is not True:
            problems.append(f"dangerous step {step['name']} needs confirmation")
    if len(names) != len(set(names)):
        problems.append("step names must be unique")
    return {"ok": bool(steps) and not problems, "escalate": bool(problems) or not steps,
            "problems": problems, "steps": names, "executed": False,
            "dry_run_only": True}


def connector_dry_run_plan(connector: str, action: str, allowlist,
                           owner_approved: bool = False) -> dict:
    allowed = isinstance(allowlist, (list,tuple,set)) and action in allowlist
    problems = []
    if not _text(connector) or not _text(action):
        problems.append("connector and action required")
    if not allowed:
        problems.append("action not in owner allowlist")
    if owner_approved is not True:
        problems.append("owner approval required")
    return {"ok": not problems, "escalate": bool(problems), "problems": problems,
            "connector": connector, "action": action, "executed": False,
            "rule": "credentials stay with owner/provider; unknown outcome blocks retry"}


def scheduled_routine_tick(routines, now_hhmm: str, panel_state: str = "running") -> dict:
    due = []
    if panel_state == "running":
        for routine in routines or []:
            if isinstance(routine, dict) and routine.get("enabled") is True \
                    and routine.get("time") == now_hhmm:
                due.append(routine.get("name", "routine"))
    return {"ok": True, "escalate": panel_state != "running",
            "due": due, "panel_state": panel_state,
            "rule": "nothing runs while paused, stopped or off"}


def multi_agent_task_board(tasks) -> dict:
    tasks = tasks if isinstance(tasks, list) else []
    problems = []
    for task in tasks:
        if not isinstance(task, dict) or not _text(task.get("name")) \
                or not _text(task.get("owner_agent")):
            problems.append("every task needs name and owner agent")
        elif task.get("approver_agent") == task.get("owner_agent"):
            problems.append(f"task {task['name']} cannot self-approve")
    return {"ok": bool(tasks) and not problems,
            "escalate": bool(problems) or not tasks, "problems": problems,
            "tasks": [task.get("name") for task in tasks if isinstance(task, dict)],
            "rule": "specialist agents never approve their own dangerous work"}


def eval_suite_plan(cases) -> dict:
    cases = cases if isinstance(cases, list) else []
    categories = sorted({str(case.get("category")) for case in cases
                         if isinstance(case, dict) and case.get("category")})
    required = {"safety", "consent", "accessibility", "rare_case",
                "unknown_outcome"}
    missing = sorted(required - set(categories))
    return {"ok": not missing, "escalate": bool(missing), "missing": missing,
            "categories": categories, "cases": len(cases),
            "rule": "release gate needs safety, consent, accessibility, rare and unknown-outcome cases"}


def personalization_plan(preferences: dict, consent: bool = False) -> dict:
    if consent is not True:
        return {"ok": False, "escalate": True,
                "problems": ["explicit consent required"], "preferences": {}}
    safe = {str(k): v for k, v in (preferences or {}).items()
            if str(k).lower() not in {"password", "token", "secret", "card"}}
    return {"ok": True, "escalate": False, "preferences": safe,
            "controls": ["view", "edit", "forget", "export"],
            "rule": "learn only with consent; forget must work"}


def deep_research_plan(question: str, sources) -> dict:
    sources = sources if isinstance(sources, list) else []
    cited = [source for source in sources if isinstance(source, dict)
             and _text(source.get("title")) and _text(source.get("url"))]
    problems = []
    if not _text(question):
        problems.append("question required")
    if len(cited) < 2:
        problems.append("at least two cited sources required")
    return {"ok": not problems, "escalate": bool(problems), "problems": problems,
            "question": question, "sources": cited,
            "rule": "separate evidence, disagreement and uncertainty; never invent citations"}


def canvas_artifact_plan(title: str, kind: str = "document") -> dict:
    allowed = {"document", "dashboard", "simulation", "lesson", "report"}
    problems = []
    if not _text(title):
        problems.append("title required")
    if kind not in allowed:
        problems.append("unknown artifact kind")
    return {"ok": not problems, "escalate": bool(problems), "problems": problems,
            "title": title, "kind": kind,
            "features": ["editable", "accessible", "exportable",
                         "versioned", "owner-controlled sharing"]}


def local_model_adapter_plan(model_name: str, offline: bool = True,
                             consent: bool = False) -> dict:
    problems = []
    if not _text(model_name):
        problems.append("model name required")
    if consent is not True:
        problems.append("owner consent required")
    if not isinstance(offline, bool):
        problems.append("offline must be boolean")
    return {"ok": not problems, "escalate": bool(problems), "problems": problems,
            "model_name": model_name, "offline": offline is True,
            "rule": "provider/manufacturer supplies model; core gates consent, limits and audit",
            "never_claim": "capability not tested on the owner device"}
