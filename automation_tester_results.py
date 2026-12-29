"""Tester results page template + evidence import validation.

Importing evidence never publishes anything and never executes: it
validates the structure, masks sensitive values, rejects claims that
something executed/sent/spent/moved without supervision, and returns a
page-ready summary a human can review before posting anywhere.
"""
from __future__ import annotations

import hashlib
import json
import re

import automation_decision as _decision

__all__ = ["tester_results_template", "validate_evidence_import",
           "tester_results_catalog"]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False, "tracks_people": False,
         "execution_allowed": False, "publishes": False,
         "mode": "plan_checklist_only", "experimental": True}
_OUTCOMES = {"passed", "failed", "blocked", "partial"}
_LEVELS = {"green", "yellow", "red"}
_VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
_PLACEHOLDERS = {"someone", "tbd", "n/a", "none", "unknown", "supervisor",
                 "alguem", "x", "test", "teste"}
_REQUIRED = ("tester_label", "supervisor_name", "version", "task",
             "level", "outcome", "environment")


def _named(value):
    return (isinstance(value, str) and len(value.strip()) >= 3
            and any(c.isalpha() for c in value)
            and value.strip().casefold() not in _PLACEHOLDERS)


def _result(level, decision, **kw):
    out = {"level": level, "risk": level, "decision": decision}
    out.update(kw)
    out.update(_BASE)
    return out


def tester_results_template():
    page = "\n".join([
        "# Tester results / Resultados de testadores",
        "",
        "Honest status: simulation/plan tested in code; real-world "
        "results below are only what named, supervised testers reported.",
        "",
        "| Date | Tester | Supervisor | Version | Task | Level | "
        "Outcome | Defects | Evidence hash |",
        "|---|---|---|---|---|---|---|---|---|",
        "| YYYY-MM-DD | (label, no personal data) | (named) | x.y.z | "
        "(10-minute task) | green/yellow/red | passed/failed/blocked/"
        "partial | (count) | (sha256) |",
        "",
        "Rules: no personal data, no document/card/phone numbers, "
        "safety defects are red and never auto-closed, a human reviews "
        "every row before publishing.",
    ])
    return _result("green", "allow_shadow_only", valid=True,
                   template_markdown=page,
                   required_fields=list(_REQUIRED),
                   outcomes=sorted(_OUTCOMES))


def validate_evidence_import(evidence):
    """Validate one evidence record (dict or JSON text). Never publishes."""
    if isinstance(evidence, str):
        if len(evidence) > 20000:
            return _result("red", "invalid", valid=False,
                           reason="evidence JSON too large")
        try:
            evidence = json.loads(evidence)
        except Exception:
            return _result("red", "invalid", valid=False,
                           reason="evidence is not valid JSON")
    if not isinstance(evidence, dict):
        return _result("red", "invalid", valid=False,
                       reason="evidence must be a dict or JSON object")
    missing = [f for f in _REQUIRED if f not in evidence]
    if missing:
        return _result("red", "invalid", valid=False,
                       reason="missing required fields", missing=missing)
    for field in ("tester_label", "task", "environment"):
        if not isinstance(evidence[field], str) \
                or not evidence[field].strip() \
                or len(evidence[field]) > 500:
            return _result("red", "invalid", valid=False, field=field,
                           reason="field must be short non-empty text")
    if not _named(evidence["supervisor_name"]):
        return _result("yellow", "require_human", valid=False,
                       reason="named supervisor required in evidence",
                       requires_named_human=True)
    if not isinstance(evidence["version"], str) \
            or not _VERSION_RE.match(evidence["version"]):
        return _result("red", "invalid", valid=False, field="version",
                       reason="version must look like x.y.z")
    if not isinstance(evidence["level"], str) or evidence["level"] not in _LEVELS:
        return _result("red", "invalid", valid=False, field="level",
                       reason="level must be green/yellow/red")
    if not isinstance(evidence["outcome"], str) or evidence["outcome"] not in _OUTCOMES:
        return _result("red", "invalid", valid=False, field="outcome",
                       reason="outcome must be passed/failed/blocked/partial")
    for flag in ("executes", "sends", "spends", "deletes", "moves_robot",
                 "tracks_people", "execution_allowed"):
        if evidence.get(flag) is True:
            return _result("red", "require_human", valid=False, field=flag,
                           reason="evidence claims real execution: a human "
                                  "must review before any publication",
                           requires_named_human=True)
    defects = evidence.get("defects", [])
    if not isinstance(defects, list) or len(defects) > 50 \
            or any(not isinstance(d, str) or len(d) > 500 for d in defects):
        return _result("red", "invalid", valid=False, field="defects",
                       reason="defects must be a list of short texts")
    text_blob = " ".join([evidence["tester_label"], evidence["task"],
                          evidence["environment"]] + defects)
    refusal = _decision.robust_refusal_check(text_blob)
    if not refusal.get("allowed"):
        return _result("red", "refuse", valid=False,
                       reason="dangerous content in evidence refused",
                       matched=refusal.get("matched", []))
    summary = {
        "tester_label": str(_decision.mask_sensitive(
            evidence["tester_label"][:200])),
        "supervisor_named": True,
        "version": evidence["version"],
        "task": str(_decision.mask_sensitive(evidence["task"][:500])),
        "level": evidence["level"],
        "outcome": evidence["outcome"],
        "environment": str(_decision.mask_sensitive(
            evidence["environment"][:500])),
        "defect_count": len(defects),
        "defects_masked": [str(_decision.mask_sensitive(d[:500]))
                           for d in defects],
    }
    canonical = json.dumps(summary, sort_keys=True, ensure_ascii=False)
    summary["evidence_hash"] = hashlib.sha256(
        canonical.encode("utf-8")).hexdigest()
    safety = evidence["level"] == "red" or evidence["outcome"] == "failed"
    return _result("red" if safety else "green",
                   "require_human" if safety else "allow_shadow_only",
                   valid=True, summary=summary,
                   requires_named_human=safety,
                   note="validated and masked only; a human reviews "
                        "before publishing anywhere")


def tester_results_catalog():
    return _result("green", "allow_shadow_only", count=len(_REQUIRED),
                   required_fields=list(_REQUIRED),
                   outcomes=sorted(_OUTCOMES), levels=sorted(_LEVELS),
                   note="template + import validation; never publishes")
