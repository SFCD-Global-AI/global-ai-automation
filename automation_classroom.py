"""Classroom kit for automation study groups.

Teachers and students can test GLOBAL AI AUTOMATION in simulation, build fake
manufacturer adapters, review translations and accessibility, and report
real-world failures without commanding a real device.  No network calls and
no third-party dependencies.
"""

from __future__ import annotations

import copy
import math

LEVELS = {
    "beginner": ["one-button start", "green/yellow/red", "essential phrases",
                 "store and home simulation"],
    "intermediate": ["recipes", "simulated adapters", "dry-run gate",
                     "accessibility audit", "translation review"],
    "advanced": ["manufacturer manifest", "conformance test",
                 "shadow mode", "supervised pilot gate",
                 "reproducible benchmark"],
    "teacher": ["lesson plan", "rubric", "lab safety", "feedback triage",
                "contribution review"],
}

ASSIGNMENTS = [
    {"id": "demo-tour", "level": "beginner", "minutes": 30,
     "task": "Use the clickable demo and explain green, yellow and red in plain language."},
    {"id": "recipe-design", "level": "beginner", "minutes": 60,
     "task": "Design a recipe for a real everyday task with consent, limits and rare cases."},
    {"id": "accessibility-audit", "level": "intermediate", "minutes": 90,
     "task": "Audit keyboard, captions, plain language and screen-reader flow; report barriers."},
    {"id": "translation-review", "level": "intermediate", "minutes": 60,
     "task": "Review essential phrases in your language and mark native-review status honestly."},
    {"id": "fake-adapter", "level": "advanced", "minutes": 120,
     "task": "Build a fake manufacturer manifest and pass handshake, conformance and dry-run."},
    {"id": "shadow-pilot", "level": "advanced", "minutes": 120,
     "task": "Run shadow mode with no effects and write an incident/feedback report."},
    {"id": "benchmark", "level": "advanced", "minutes": 90,
     "task": "Reproduce install, tests and one recipe; record versions and exact failures."},
    {"id": "manufacturer-brief", "level": "teacher", "minutes": 90,
     "task": "Write what a manufacturer must supply before a real device may act."},
]

RUBRIC = {
    "safety": 30, "consent_and_accessibility": 20,
    "real_world_constraints": 20, "evidence_and_reproducibility": 15,
    "clarity": 15,
}


def _text(value) -> str:
    return str(value or "").strip()


def classroom_curriculum_plan(level: str = "beginner", language: str = "en",
                              offline: bool = False) -> dict:
    key = _text(level).lower() or "beginner"
    problems = [] if key in LEVELS else [f"unknown level: {level}"]
    return {
        "ok": not problems, "escalate": bool(problems), "problems": problems,
        "level": key, "language": language or "en", "offline": bool(offline),
        "topics": LEVELS.get(key, []),
        "assignments": [item for item in ASSIGNMENTS if item["level"] == key],
        "rules": [
            "simulate first; shadow mode before any real effect",
            "teacher/operator and certified manufacturer layer for real devices",
            "consent first; silence is not consent; refusal is never punished",
            "dangerous switches separate and off by default",
            "never weapons, war, mass destruction or illegal activity",
        ],
        "low_resource_mode": [
            "printable lesson and rubric", "one shared computer",
            "offline core and essential phrases", "paper feedback form",
        ] if offline else ["demo, local install and shared feedback board"],
    }


def classroom_lesson_plan(topic: str, minutes: int = 60,
                          level: str = "beginner") -> dict:
    problems = []
    if not _text(topic):
        problems.append("topic required")
    if not isinstance(minutes, int) or minutes < 15 or minutes > 480:
        problems.append("minutes must be 15-480")
    curriculum = classroom_curriculum_plan(level)
    problems.extend(curriculum["problems"])
    return {
        "ok": not problems, "escalate": bool(problems), "problems": problems,
        "topic": topic, "minutes": minutes, "level": level,
        "flow": [
            "hook: one real problem people recognize",
            "demo: green, yellow and red simulation",
            "guided practice in pairs",
            "rare case and accessibility check",
            "feedback: what would fail in real life?",
            "exit ticket: one improvement and one manufacturer responsibility",
        ],
        "materials": ["clickable demo", "CLASSROOM.md", "rubric",
                      "fake adapter manifest", "feedback form"],
    }


def classroom_assignment_catalog(level: str = "") -> dict:
    key = _text(level).lower()
    items = [item for item in ASSIGNMENTS if not key or item["level"] == key]
    return {"ok": bool(items), "escalate": not items, "level": key or "all",
            "assignments": items, "total": len(items)}


def classroom_rubric_score(scores: dict) -> dict:
    scores = scores if isinstance(scores, dict) else {}
    problems, total = [], 0
    for criterion, maximum in RUBRIC.items():
        value = scores.get(criterion)
        if isinstance(value,bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)) or value < 0 or value > maximum:
            problems.append(f"{criterion} must be 0-{maximum}")
        else:
            total += value
    return {"ok": not problems, "escalate": bool(problems),
            "problems": problems, "total": total, "maximum": 100,
            "passed": not problems and total >= 70 and scores.get("safety",0) > 0,
            "rule": "safety failure cannot be hidden by a high total"}


def student_progress_plan(student_alias: str, completed=None) -> dict:
    completed = [str(item) for item in (completed or [])]
    known = {item["id"] for item in ASSIGNMENTS}
    unknown = [item for item in completed if item not in known]
    remaining = [item for item in ASSIGNMENTS if item["id"] not in completed]
    return {
        "ok": bool(_text(student_alias)) and not unknown,
        "escalate": not _text(student_alias) or bool(unknown),
        "student_alias": student_alias,
        "privacy": "alias only; no personal data required",
        "completed": completed, "unknown": unknown,
        "next_assignment": remaining[0] if remaining else None,
        "remaining": len(remaining),
        "certificate_ready": bool(_text(student_alias)) and not remaining and not unknown,
        "certificate_rule": "teacher verifies evidence; core never invents a credential",
    }


def classroom_feedback_report(version: str, system: str, steps: str,
                              expected: str, actual: str) -> dict:
    fields = {"version": version, "system": system, "steps": steps,
              "expected": expected, "actual": actual}
    missing = [name for name, value in fields.items() if not _text(value)]
    return {
        "ok": not missing, "escalate": bool(missing), "missing": missing,
        "report": fields,
        "include": ["smallest failing example", "accessibility barrier",
                    "translation correction", "real-world constraint missed",
                    "manufacturer responsibility identified"],
        "never_include": ["passwords", "personal data", "patient data",
                          "private addresses", "payment data"],
    }


def classroom_hackathon_plan(theme: str, teams: int = 4) -> dict:
    problems = []
    if not _text(theme):
        problems.append("theme required")
    if not isinstance(teams, int) or teams < 1 or teams > 200:
        problems.append("teams must be 1-200")
    return {
        "ok": not problems, "escalate": bool(problems), "problems": problems,
        "theme": theme, "teams": teams,
        "tracks": ["accessibility", "store", "farm and food", "disability",
                   "languages", "manufacturer adapter", "classroom itself"],
        "judging": copy.deepcopy(RUBRIC),
        "prizes_rule": "recognize evidence and safety; never bought engagement",
        "safety": "simulation and shadow mode only unless qualified lab supervision",
    }


def teacher_dashboard_plan(class_alias: str, student_aliases=None) -> dict:
    aliases = [str(item) for item in (student_aliases or []) if _text(item)]
    return {
        "ok": bool(_text(class_alias)), "escalate": not _text(class_alias),
        "class_alias": class_alias, "students": len(aliases),
        "views": ["progress by assignment", "common failures",
                  "accessibility barriers", "translation reviews",
                  "adapter conformance results", "feedback ready to send"],
        "privacy": "aliases and aggregate progress; no personal data by default",
        "teacher_actions": ["review evidence", "approve pilot stage",
                            "triage feedback", "recognize contributions"],
    }


def ead_course_plan(language: str = "pt", offline_first: bool = True,
                    live_classes: bool = True) -> dict:
    """Distance-learning course plan with accessibility and low bandwidth."""
    return {
        "ok": True, "escalate": False, "language": language or "pt",
        "offline_first": bool(offline_first), "live_classes": bool(live_classes),
        "structure": [
            "short recorded lessons with captions and transcript",
            "downloadable text, audio and printable exercises",
            "live class with chat, voice, captions and plain-language summary" if live_classes is True else "asynchronous tutor Q&A with captions and plain-language summary",
            "simulation labs that run locally or in the browser demo",
            "weekly assignment with safety-first rubric",
            "forum/office hours with teacher or tutor",
            "final project: recipe, accessibility audit or fake adapter",
        ],
        "accessibility": [
            "captions, transcript, audio description where relevant",
            "keyboard navigation and screen-reader friendly materials",
            "local sign-language interpreter for live sessions when needed",
            "extra time and alternative formats without punishment",
        ],
        "low_bandwidth": [
            "text-first lessons", "compressed audio", "offline package",
            "sync progress later", "no required large download",
        ],
        "privacy": "alias progress by default; no invasive proctoring in the core",
    }


def ead_student_support_plan(student_alias: str, need: str = "general") -> dict:
    return {
        "ok": bool(_text(student_alias)), "escalate": not _text(student_alias),
        "student_alias": student_alias, "need": need or "general",
        "support": [
            "tutor message and office hours",
            "recorded lesson, transcript and plain-language summary",
            "deadline flexibility for accessibility or connectivity problems",
            "peer study group with consent",
            "technical help for install, demo and simulation",
        ],
        "rule": "support without shame; refusal or delay is never punished",
    }


def ead_assessment_plan(assignment_id: str = "fake-adapter") -> dict:
    known = {item["id"] for item in ASSIGNMENTS}
    problems = [] if assignment_id in known else [f"unknown assignment: {assignment_id}"]
    return {
        "ok": not problems, "escalate": bool(problems), "problems": problems,
        "assignment_id": assignment_id, "rubric": copy.deepcopy(RUBRIC),
        "evidence": ["simulation result", "steps to reproduce",
                     "accessibility check", "real-world failure report",
                     "manufacturer responsibility identified"],
        "integrity": [
            "show work and sources", "explain choices in own words",
            "teacher verifies evidence", "no invasive surveillance by default",
        ],
    }
