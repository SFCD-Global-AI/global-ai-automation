"""Release and dissemination readiness without inflated claims.

Readiness here means evidence a stranger can check: tests, a demo,
installation instructions, honest maturity labels, feedback paths and
native-speaker review status. It never turns simulated work into a
claim that a real robot, vehicle, hospital or company already uses it.
"""

from __future__ import annotations


def release_readiness_report(version: str, recipes: int, tests: int,
                             ci_green: bool = False,
                             demo_public: bool = False,
                             package_public: bool = False) -> dict:
    """Summarize what is proven and what still blocks a public release."""
    problems = []
    if not str(version or "").strip():
        problems.append("version required")
    if isinstance(recipes,bool) or not isinstance(recipes, int) or recipes <= 0:
        problems.append("positive recipe count required")
    if isinstance(tests,bool) or not isinstance(tests, int) or tests <= 0:
        problems.append("positive test count required")
    evidence = {
        "ci_green": ci_green is True,
        "demo_public": demo_public is True,
        "package_public": package_public is True,
    }
    missing = [name for name, present in evidence.items() if not present]
    return {
        "ok": not problems,
        "escalate": bool(problems or missing),
        "problems": problems,
        "version": version,
        "recipes": recipes,
        "tests": tests,
        "evidence": evidence,
        "missing_evidence": missing,
        "ready_to_announce": not problems and not missing,
        "honest_claims": [
            "recipes plan, draft, check, alert and supervise",
            "simulators do not move real machines",
            "critical sectors need qualified professionals and certified layers",
            "experimental recipes still need domain and native-speaker review",
        ],
    }


def dissemination_readiness_plan(owner: str) -> dict:
    """Prepare public outreach that asks for testing, not blind trust."""
    problems = []
    if not str(owner or "").strip():
        problems.append("named owner required")
    return {
        "ok": not problems,
        "escalate": bool(problems),
        "problems": problems,
        "owner": owner,
        "before_posting": [
            "confirm public version, recipe count and test count",
            "open the public demo and package page as a stranger would",
            "state experimental maturity and permanent exclusions plainly",
            "ask for translation corrections, platform tests and recipe ideas",
            "follow each community's rules; no spam and no bought engagement",
        ],
        "feedback_to_request": [
            "install on Windows, macOS and Linux and report exact errors",
            "correct essential phrases in your language",
            "try the demo with voice, captions, keyboard and screen reader",
            "propose one everyday task that is missing or unclear",
            "review one hero recipe for rare cases and unsafe assumptions",
        ],
        "measure": [
            "real installs and demo completions",
            "issues and pull requests from outside contributors",
            "translation corrections accepted",
            "first supervised real-world pilot, if one happens",
        ],
        "never_claim": [
            "guaranteed income or users",
            "real robot or vehicle control by this core",
            "medical, legal or safety certification",
            "complete translation before native-speaker review",
        ],
    }


def recipe_depth_audit(recipes: list[dict]) -> dict:
    """Count maturity/risk from registry-shaped recipe dictionaries."""
    total = len(recipes or [])
    by_maturity: dict[str, int] = {}
    by_risk: dict[str, int] = {}
    for recipe in recipes or []:
        maturity = str(recipe.get("maturity", "unknown"))
        risk = str(recipe.get("risk", "unknown"))
        by_maturity[maturity] = by_maturity.get(maturity, 0) + 1
        by_risk[risk] = by_risk.get(risk, 0) + 1
    return {
        "ok": total > 0,
        "escalate": total == 0,
        "total": total,
        "by_maturity": by_maturity,
        "by_risk": by_risk,
        "next": "deepen heroes and higher-risk experimental recipes first",
        "promotion_rule": "preview needs examples, deeper tests and review; stable needs real-user evidence",
    }


AI_FEATURE_PARITY = [
    ("persistent_memory", "partial", "owner-controlled memory with forget and provenance"),
    ("tool_calling", "partial", "typed tools with allowlists, dry-run and audit"),
    ("computer_use", "missing", "screen understanding and supervised clicks/typing"),
    ("browser_automation", "partial", "owner-approved browsing with download and login guardrails"),
    ("realtime_voice", "partial", "consented voice, captions and interruption handling"),
    ("vision_multimodal", "missing", "photos, documents, scenes and accessibility descriptions"),
    ("image_video_generation", "missing", "optional media generation with disclosure"),
    ("deep_research", "partial", "multi-source research with citations and uncertainty"),
    ("rag_private_files", "partial", "local search over owner files with citations"),
    ("code_interpreter", "partial", "sandboxed code execution with no network by default"),
    ("scheduled_tasks", "partial", "routines, watches and exception alerts"),
    ("connectors", "partial", "calendar, email, files, store and device connectors"),
    ("canvas_artifacts", "partial", "editable documents, dashboards and simulations"),
    ("multi_agent", "partial", "specialist agents with no self-approval"),
    ("personalization", "partial", "preferences learned only with consent and forget controls"),
    ("live_translation", "partial", "speech translation with native-review warnings"),
    ("evals_guardrails", "partial", "adversarial tests, red-team cases and release gates"),
    ("on_device_models", "missing", "small local models for privacy and offline use"),
    ("robotics_vla", "missing", "vision-language-action through certified robot layers"),
    ("world_models", "missing", "simulation before real-world action"),
    ("proactive_alerts", "partial", "exception-only alerts, no spam"),
    ("workflow_builder", "partial", "visual no-code recipes for non-programmers"),
]


def ai_feature_parity_plan(owner: str = "GLOBAL") -> dict:
    """Map capabilities seen in current AI products to honest project status."""
    counts = {}
    for _, status, _ in AI_FEATURE_PARITY:
        counts[status] = counts.get(status, 0) + 1
    return {
        "ok": True,
        "escalate": False,
        "owner": owner,
        "counts": counts,
        "features": [
            {"feature": name, "status": status, "next_step": step}
            for name, status, step in AI_FEATURE_PARITY
        ],
        "rules": [
            "adapt ideas, never copy proprietary code or text",
            "optional connectors and models stay outside the zero-dependency core",
            "consent, limits, confirmation, audit and safe stop apply to every feature",
            "never weapons, war, mass destruction, attacks, fraud or spying",
        ],
    }
