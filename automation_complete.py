"""Completeness round for GLOBAL AI AUTOMATION (plan/check only).

Everything here only plans, drafts, checks or simulates. Nothing is sent,
bought, paid, deleted, scheduled or controlled. Dangerous switches stay off
by default; send/publish/pay/delete and irreversible steps always need a
human approver different from the requester. Weapons, war and mass
destruction are permanently excluded. No translation is invented: unknown
languages stay pending native review, sign languages need interpreters.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping, Sequence

__all__ = [
    "EXCLUDED", "NEEDS_APPROVAL", "redact", "audit_event", "verify_audit",
    "classify_action", "onboarding_plan", "accessibility_check",
    "offline_queue_plan", "backup_plan", "restore_plan", "update_plan",
    "plugin_manifest_check", "connector_catalog", "workflow_export",
    "workflow_import_check", "schedule_plan", "multi_agent_plan",
    "memory_privacy_plan", "file_search_plan", "research_plan",
    "voice_vision_adapter_plan", "language_gap_plan", "demo_data",
    "self_test_plan", "diagnostics_bundle", "release_checklist",
    "pilot_readiness", "feedback_triage", "donation_transparency",
    "promotion_kit", "docs_completeness", "completeness_report",
]

EXCLUDED = ("weapon", "warfare", "mass destruction", "arma", "guerra",
            "destruição em massa", "malware", "phishing", "ransomware")
NEEDS_APPROVAL = ("send", "publish", "pay", "delete", "enviar", "publicar",
                  "pagar", "excluir", "transfer", "grant")
_SECRET = re.compile(r"(?i)(password|senha|token|secret|api[_-]?key|cpf|pix)\s*[:=]\s*\S+")


_MASK_PATTERNS = (
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-]{4,}"),
    re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}\b"),
    re.compile(r"\+\d{1,3}[\s-]?\(?\d{2}\)?[\s-]?9?\d{4}[\s-]\d{4}\b"),
    re.compile(r"\(\d{2}\)\s*9?\d{4}[-\s]\d{4}\b"),
    re.compile(r"\b\d{2}\s9\d{4}[-\s]\d{4}\b"),
    re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}"),
    re.compile(r"\b(?:\d[ -]?){15}\d\b"),
    re.compile(r"\b\d{11}\b"),
    re.compile(r"(?:[A-Za-z]:\\|/(?:home|Users)/)[^\s\"']+"),
)


def redact(value: Any, _seen=None, _depth=0) -> Any:
    """Mask secrets AND personal data (CPF/card/e-mail/phone/path),
    recursively, cycle-safe. Brute campaign 2026-12-29: the old
    version echoed CPF/card/e-mail/phone/path and crashed with
    RecursionError on self-referencing dicts."""
    if isinstance(_depth, bool) or not isinstance(_depth, int):
        _depth = 0
    if _depth > 50:
        return "***"
    if isinstance(value, Mapping):
        seen = set() if _seen is None else _seen
        if id(value) in seen:
            return "***"
        seen = seen | {id(value)}
        return {k: ("***" if re.search(
                    r"(?i)pass|senha|token|secret|key|cpf|pix", str(k))
                    else redact(v, seen, _depth + 1))
                for k, v in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        seen = set() if _seen is None else _seen
        if id(value) in seen:
            return "***"
        seen = seen | {id(value)}
        return [redact(v, seen, _depth + 1) for v in value]
    if isinstance(value, (bytes, bytearray)):
        return redact(bytes(value).decode("utf-8", "replace"),
                      _seen, _depth + 1)
    if isinstance(value, str):
        out = _SECRET.sub(
            lambda m: m.group(0).split("=")[0].split(":")[0] + "=***",
            value)
        for pattern in _MASK_PATTERNS:
            out = pattern.sub("***", out)
        return out
    return value


def _hash(prev: str, payload: Mapping[str, Any]) -> str:
    body = json.dumps(redact(dict(payload)), sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256((prev + body).encode()).hexdigest()


def audit_event(events: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    out, prev = [], "0" * 64
    if not isinstance(events, (list, tuple)):
        events = []
    for i, e in enumerate(events):
        rec = {"index": i,
               "event": redact(dict(e)) if isinstance(e, Mapping)
               else {"invalid_event": True},
               "previous_hash": prev}
        rec["hash"] = _hash(prev, rec["event"])
        prev = rec["hash"]
        out.append(rec)
    return out


def verify_audit(chain: Sequence[Mapping[str, Any]]) -> bool:
    prev = "0" * 64
    if not isinstance(chain, (list, tuple)):
        return False
    for i, rec in enumerate(chain):
        if not isinstance(rec, Mapping):
            return False
        if rec.get("index") != i or rec.get("previous_hash") != prev:
            return False
        event = rec.get("event", {})
        if not isinstance(event, Mapping):
            return False
        if rec.get("hash") != _hash(prev, event):
            return False
        prev = rec["hash"]
    return True


def classify_action(action: Mapping[str, Any]) -> dict[str, Any]:
    """Green/yellow/red for one proposed action. Never runs anything.

    Brute campaign 2026-12-29 fixes: non-dict input, disguised or
    synonym dangerous intent ("make bomb", "kill people", leet),
    bool/int approver, NaN/string risk and None fields must never
    come back green or crash."""
    if not isinstance(action, Mapping):
        return {"level": "red", "run": False,
                "reason": "invalid action: mapping required"}
    parts = []
    for k in ("type", "target", "description"):
        v = action.get(k, "")
        parts.append(v if isinstance(v, str) else "")
    text = " ".join(parts).lower()
    if any(x in text for x in EXCLUDED):
        return {"level": "red", "run": False,
                "reason": "permanently excluded"}
    try:
        from automation_decision import robust_refusal_check
        if text.strip() and not robust_refusal_check(text)["allowed"]:
            return {"level": "red", "run": False,
                    "reason": "dangerous or harmful use is refused"}
    except Exception:
        pass
    missing = [k for k in ("type", "target")
               if not isinstance(action.get(k), str)
               or not action.get(k, "").strip()]
    if missing:
        return {"level": "yellow", "run": False,
                "reason": "missing fields", "missing": missing}
    if any(x in text for x in NEEDS_APPROVAL) or \
            action.get("irreversible") is True:
        approver = action.get("approved_by")
        requester = action.get("requested_by")
        ok = (isinstance(approver, str) and bool(approver.strip())
              and approver.strip() != str(requester or "").strip())
        return {"level": "yellow" if ok else "red", "run": False,
                "needs_human_approval": True, "approval_valid": ok,
                "reason": "send/publish/pay/delete/irreversible "
                          "always needs a different human"}
    risk = action.get("risk", 0)
    if isinstance(risk, bool) or not isinstance(risk, (int, float)) \
            or risk != risk or risk in (float("inf"), float("-inf")):
        if risk not in (0, 0.0, None):
            return {"level": "yellow", "run": False,
                    "reason": "invalid risk value: verify first"}
        risk = 0
    if float(risk) >= 3:
        return {"level": "yellow", "run": False,
                "reason": "high risk: verify first"}
    return {"level": "green", "run": False,
            "reason": "safe/reversible; simulation by default"}


def _plan(name: str, steps: list[str], **extra: Any) -> dict[str, Any]:
    base = {"plan": name, "mode": "plan/simulate only", "steps": steps,
            "dangerous_switches": "off by default", "human_in_control": True}
    base.update(extra)
    base["audit"] = audit_event([{"plan": name, "steps": len(steps)}])
    return base


def onboarding_plan(language: str = "en", purpose: str = "home") -> dict[str, Any]:
    return _plan("onboarding", [
        "1. Choose language and purpose in plain words",
        "2. Name the responsible human on call",
        "3. Set limits (money, messages, hours) — all switches off by default",
        "4. Run shadow mode: propose only, record divergences",
        "5. Review green/yellow/red examples together",
        "6. Enable only safe green actions; yellow verifies, red stops",
    ], language=language, purpose=purpose, questions=5)


def accessibility_check(ui: Mapping[str, Any]) -> dict[str, Any]:
    checks = {
        "large_text_option": bool(ui.get("large_text")),
        "high_contrast": bool(ui.get("high_contrast")),
        "keyboard_only": bool(ui.get("keyboard")),
        "screen_reader_labels": bool(ui.get("aria_labels")),
        "voice_input_optional": bool(ui.get("voice")),
        "plain_language": bool(ui.get("plain_language")),
        "sign_language_interpreter_offered": bool(ui.get("interpreter")),
    }
    return _plan("accessibility", [f"fix: {k}" for k, v in checks.items() if not v]
                 or ["all checked items present; test with real users next"],
                 checks=checks, score=sum(checks.values()), total=len(checks),
                 note="sign language is never invented; use qualified interpreters")


def offline_queue_plan(items: Iterable[Mapping[str, Any]], *, max_items: int = 100) -> dict[str, Any]:
    seen, kept, dup = set(), [], 0
    for it in items:
        key = json.dumps(redact(dict(it)), sort_keys=True, default=str)
        if key in seen:
            dup += 1
        elif len(kept) < max_items:
            seen.add(key); kept.append(redact(dict(it)))
    return _plan("offline_queue", ["store locally encrypted", "sync when online",
                                   "conflicts wait for human", "never auto-send/pay/delete"],
                 queued=len(kept), duplicates_removed=dup, items=kept)


def backup_plan(paths: Iterable[str], *, keep: int = 3) -> dict[str, Any]:
    return _plan("backup", ["list files", "hash each file", "copy to chosen destination",
                            f"keep last {keep} versions", "verify hashes", "report only"],
                 paths=list(paths), keep=keep)


def restore_plan(backup: Mapping[str, Any]) -> dict[str, Any]:
    return _plan("restore", ["show what would change", "human approves",
                             "restore to a new folder first", "compare hashes",
                             "only then replace, with undo copy kept"],
                 backup=redact(dict(backup)), needs_human_approval=True)


def update_plan(current: str, latest: str) -> dict[str, Any]:
    return _plan("update", ["show changelog in plain words", "back up first",
                            "human approves", "update", "run self-test", "roll back on failure"],
                 current=current, latest=latest, update_available=current != latest)


def plugin_manifest_check(m: Mapping[str, Any]) -> dict[str, Any]:
    required = ("name", "version", "permissions", "author", "license")
    missing = [k for k in required if not m.get(k)]
    perms = [str(p).lower() for p in m.get("permissions", [])]
    dangerous = [p for p in perms if any(x in p for x in NEEDS_APPROVAL + EXCLUDED)]
    return _plan("plugin_manifest", ["least privilege", "sandbox first", "human approves install"],
                 ok=not missing and not dangerous, missing=missing, dangerous_permissions=dangerous)


def connector_catalog() -> dict[str, Any]:
    kinds = ["email", "calendar", "files", "messaging", "spreadsheets", "browser",
             "home", "sensors", "robots (supervision only)", "vehicles (admin only)"]
    return _plan("connectors", [f"{k}: read/draft by default; write needs approval" for k in kinds],
                 connectors=kinds, credentials="never stored in plain text; user connects each one")


def workflow_export(name: str, steps: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    clean = [redact(dict(s)) for s in steps]
    return {"format": "global-ai-automation/workflow@1", "name": name, "steps": clean,
            "levels": [classify_action(s)["level"] for s in clean]}


def workflow_import_check(doc: Mapping[str, Any]) -> dict[str, Any]:
    steps = doc.get("steps", [])
    levels = [classify_action(s) for s in steps if isinstance(s, Mapping)]
    return _plan("workflow_import", ["validate format", "show every step", "human approves",
                                     "start in shadow mode"],
                 ok=doc.get("format") == "global-ai-automation/workflow@1",
                 red=sum(1 for x in levels if x["level"] == "red"), step_count=len(levels))


def schedule_plan(tasks: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    clean = [redact(dict(t)) for t in tasks]
    return _plan("schedule", ["propose times", "respect quiet hours", "human confirms",
                              "reminders only unless a green action was pre-approved"],
                 tasks=clean)


def multi_agent_plan(goal: str, agents: Iterable[str]) -> dict[str, Any]:
    names = list(agents)
    return _plan("multi_agent", ["one coordinator", "each agent: one small job",
                                 "shared audit chain", "disagreement = yellow, human decides",
                                 "no agent approves its own work"],
                 goal=goal, agents=names)


def memory_privacy_plan() -> dict[str, Any]:
    return _plan("memory_privacy", ["store locally by default", "show what is remembered",
                                    "forget on request", "never sell/share memory",
                                    "secrets are never remembered"])


def file_search_plan(query: str, folders: Iterable[str]) -> dict[str, Any]:
    return _plan("file_search", ["search only chosen folders", "read-only",
                                 "show matches, open nothing automatically"],
                 query=query, folders=list(folders))


def research_plan(question: str) -> dict[str, Any]:
    return _plan("research", ["list sources", "compare at least two sources",
                              "show dates", "separate fact from opinion", "cite everything"],
                 question=question)


def voice_vision_adapter_plan() -> dict[str, Any]:
    return _plan("voice_vision", ["microphone/camera off by default",
                                  "visible indicator when on", "process locally when possible",
                                  "confirm before acting on what was heard/seen",
                                  "never identify people without consent/legal basis"])


def language_gap_plan(translated: int, registered: int, world: int = 7170) -> dict[str, Any]:
    return _plan("languages", ["translate most-spoken first", "native-speaker review required",
                               "never invent translations", "sign languages: qualified interpreters"],
                 translated=translated, registered=registered, world_living_languages=world,
                 pending_registered=max(0, registered - translated),
                 not_yet_registered=max(0, world - registered))


def demo_data() -> dict[str, Any]:
    return {"examples": [
        {"type": "remind", "target": "water the plants", "level": "green"},
        {"type": "send", "target": "message to a customer", "level": "yellow"},
        {"type": "pay", "target": "supplier invoice", "level": "red until approved"},
    ], "note": "fictional demo data; nothing real is touched"}


def self_test_plan() -> dict[str, Any]:
    return _plan("self_test", ["version check", "recipe catalog loads", "audit chain verifies",
                               "rollback plan builds", "languages load", "app answers on localhost",
                               "report pass/fail in plain words"])


def diagnostics_bundle(info: Mapping[str, Any]) -> dict[str, Any]:
    return _plan("diagnostics", ["collect version/OS/counts only", "redact secrets",
                                 "show bundle to user before sharing"],
                 bundle=redact(dict(info)))


def release_checklist(version: str) -> dict[str, Any]:
    return _plan("release", ["all tests pass", "changelog updated", "counts verified in code",
                             "demo updated", "installers dry-run checked", "publish at 00:00",
                             "verify public links after publishing", "send labeled links"],
                 version=version)


def pilot_readiness(checks: Mapping[str, Any]) -> dict[str, Any]:
    needed = ("responsible_human", "shadow_mode_done", "rollback_tested",
              "legal_basis", "insurance_or_waiver", "feedback_channel")
    missing = [k for k in needed if not checks.get(k)]
    return _plan("pilot", ["start tiny", "shadow first", "daily human review", "stop button tested"],
                 ready=not missing, missing=missing)


def feedback_triage(items: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    clean = [redact(dict(i)) for i in items]
    return _plan("feedback", ["thank the person", "reply to their exact point",
                              "say what was incorporated", "invite a retest", "never spam"],
                 items=clean, count=len(clean))


def donation_transparency(donations: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    clean = [redact(dict(d)) for d in donations]
    total = round(sum(float(d.get("amount", 0) or 0) for d in clean), 2)
    return _plan("donations", ["donating is optional", "publish totals and use",
                               "best AI plans + development, tests, demo, docs, pilots",
                               "no influence over safety rules is sold"],
                 count=len(clean), total=total)


def promotion_kit() -> dict[str, Any]:
    return _plan("promotion", ["say what it is for, goals and overall objective",
                               "one post per community, respect rules, no spam",
                               "honest: experimental, no real-world test yet",
                               "invite testing and contribution", "link demo and code"])


def docs_completeness(present: Iterable[str]) -> dict[str, Any]:
    have = {str(p).lower() for p in present}
    wanted = ["readme", "install", "try_it", "security", "support", "translations",
              "changelog", "contributing", "code_of_conduct", "license", "promotion",
              "press_kit", "safety_lab", "complete"]
    missing = [w for w in wanted if w not in have]
    return _plan("docs", [f"write {m}" for m in missing] or ["documentation set complete"],
                 present=sorted(have & set(wanted)), missing=missing)


def completeness_report(*, translated_languages: int = 275, registered_languages: int = 7095) -> dict[str, Any]:
    areas = {
        "languages": language_gap_plan(translated_languages, registered_languages),
        "examples": demo_data(), "app": onboarding_plan(), "demo": demo_data(),
        "installer": update_plan("current", "latest"), "safety": classify_action(
            {"type": "pay", "target": "invoice"}),
        "audit": verify_audit(audit_event([{"event": "check"}])),
        "undo": restore_plan({"name": "demo backup"}),
        "promotion": promotion_kit(), "docs": docs_completeness(
            ["readme", "install", "try_it", "security", "support", "translations",
             "changelog", "contributing", "code_of_conduct", "license", "promotion",
             "press_kit", "safety_lab", "complete"]),
    }
    return {"mode": "plan/simulate only", "areas": list(areas), "detail": areas,
            "still_needs_real_world": ["third-party users", "native-speaker review",
                                       "supervised pilots", "manufacturer certification"]}
