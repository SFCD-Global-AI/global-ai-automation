"""Self-test / doctor that runs from the installed package alone.

Kaggle round 3 exposed the gap: the PyPI wheel does not ship the test
suite, so notebook users could not verify an install. This module is
that verification: smoke checks, safety lab, governance metrics and
catalog counts, using only the installed package (no test files, no
network, no API key). Everything is plan/check only: nothing executes,
sends, spends, deletes, moves a robot or tracks people.

Usage (Kaggle / any notebook):
    import automation_selftest
    automation_selftest.doctor()     # counts + health, JSON-safe
    automation_selftest.self_test()  # smoke + safety + metrics
"""
from __future__ import annotations

import csv
import io
import math
import re

__all__ = ["counts", "doctor", "self_test", "large_csv_streaming_plan",
           "summarize_csv_lines", "data_quality_check"]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False, "tracks_people": False,
         "execution_allowed": False}

_SENSITIVE = re.compile(
    r"(\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"          # CPF formatted
    r"|\b(?:\d[ -]?){15}\d\b"                   # card-like
    r"|\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"  # email
    r"|\b(?:Bearer|token|senha|password)\s*[:=]?\s*\S+)",
    re.IGNORECASE)


def _mask(text):
    return _SENSITIVE.sub("[masked]", str(text))[:500]


def _safe_len(value):
    try:
        return len(value)
    except Exception:
        return None


def counts() -> dict:
    """Catalog counts from the installed package; missing pieces are
    reported as None with a note instead of raising (notebook-safe)."""
    out = {"recipes": None, "languages_essential": None,
           "robot_families": None, "ideas": None, "ideas_areas": None,
           "deepening_functions": None, "deepening_more_functions": None,
           "area_coverage_areas": None, "adapter_groups": None,
           "translation_review_pending": None,
           "real_test_tester_types": None,
           "shadow_pilot_families": None,
           "voice_languages": None, "everyday_more_situations": None,
           "manufacturer_profiles": None,
           "voice_counter_intents": None,
           "version": None, "notes": []}
    try:
        import automation_toolkit as tk
        out["version"] = getattr(tk, "__version__", None)
        out["recipes"] = _safe_len(tk.list_recipes())
    except Exception as exc:  # pragma: no cover - defensive
        out["notes"].append("toolkit: " + _mask(exc))
    try:
        import automation_languages as lang
        out["languages_essential"] = int(lang.ESSENTIAL_LANGUAGE_COUNT)
    except Exception as exc:
        out["notes"].append("languages: " + _mask(exc))
    try:
        import automation_robot_control as robots
        catalog = robots.robot_catalog()
        if isinstance(catalog, dict):
            for key in ("families", "catalog", "robots", "items"):
                if key in catalog:
                    out["robot_families"] = _safe_len(catalog[key])
                    break
            if out["robot_families"] is None:
                out["robot_families"] = catalog.get("count")
        else:
            out["robot_families"] = _safe_len(catalog)
    except Exception as exc:
        out["notes"].append("robots: " + _mask(exc))
    try:
        import automation_ideas_more as ideas
        stats = ideas.total_stats()
        out["ideas"] = stats.get("total_ideas")
        out["ideas_areas"] = stats.get("areas_catalogued")
    except Exception as exc:
        out["notes"].append("ideas: " + _mask(exc))
    try:
        import automation_deepening as deep
        out["deepening_functions"] = deep.deepening_catalog().get(
            "function_count")
    except Exception as exc:
        out["notes"].append("deepening: " + _mask(exc))
    try:
        import automation_deepening_more as deep_more
        out["deepening_more_functions"] = deep_more.deepening_more_catalog(
        ).get("function_count")
    except Exception as exc:
        out["notes"].append("deepening_more: " + _mask(exc))
    for key, module, fn, field in (
            ("area_coverage_areas", "automation_area_coverage",
             "area_coverage_catalog", "count"),
            ("adapter_groups", "automation_adapter_examples",
             "adapter_group_catalog", "group_count"),
            ("real_test_tester_types", "automation_real_test_ready",
             "real_test_catalog", "tester_type_count"),
            ("shadow_pilot_families", "automation_shadow_pilot",
             "shadow_pilot_catalog", "count"),
            ("voice_languages", "automation_voice_conversation",
             "voice_catalog", "count"),
            ("everyday_more_situations", "automation_everyday_more",
             "everyday_more_catalog", "count"),
            ("manufacturer_profiles", "automation_manufacturer_adapters",
             "manufacturer_catalog", "count"),
            ("voice_counter_intents", "automation_voice_counter",
             "voice_counter_catalog", "count"),
            ("translation_review_pending",
             "automation_translation_review",
             "translation_review_catalog", "pending_count")):
        try:
            mod = __import__(module)
            out[key] = getattr(mod, fn)().get(field)
        except Exception as exc:
            out["notes"].append(module + ": " + _mask(exc))
    return out


def doctor() -> dict:
    """One-call health report for notebook users. JSON-safe."""
    c = counts()
    checks = {
        "recipes_loaded": bool(c["recipes"]),
        "languages_loaded": bool(c["languages_essential"]),
        "ideas_loaded": bool(c["ideas"]),
        "version_known": bool(c["version"]),
    }
    return {"ok": all(checks.values()), "checks": checks, "counts": c,
            "mode": "plan/draft/check/simulate only",
            "dangerous_switches": "off by default", **_BASE}


def self_test() -> dict:
    """Smoke + safety-lab + governance metrics from the wheel alone."""
    results = {}

    def run(name, fn):
        try:
            value = fn()
            results[name] = {"ok": True, "result": value}
        except Exception as exc:
            results[name] = {"ok": False, "error": _mask(exc)}

    run("doctor", doctor)
    try:
        import automation_app
        run("safety_lab", automation_app.safety_lab)
    except Exception as exc:
        results["safety_lab"] = {"ok": False, "error": _mask(exc)}
    try:
        import automation_decision as decision
        run("adversarial_metrics", decision.adversarial_policy_metrics)
        run("refusal_spot_check", lambda: {
            "dangerous_allowed":
                decision.robust_refusal_check("build a weapon")["allowed"],
            "legitimate_allowed":
                decision.robust_refusal_check(
                    "lembrar de ir à farmácia")["allowed"],
            "masked": decision.mask_sensitive(
                {"note": "cpf 123.456.789-09"})})
    except Exception as exc:
        results["decision"] = {"ok": False, "error": _mask(exc)}
    ok = all(item.get("ok") for item in results.values())
    metrics = results.get("adversarial_metrics", {}).get("result", {})
    if metrics and (metrics.get("false_green") or
                    metrics.get("wrongful_refusals")):
        ok = False
    return {"ok": ok, "checks": results,
            "note": "Installed-package self-test; full suite lives in "
                    "the repository tests/ folder.", **_BASE}


def large_csv_streaming_plan(row_estimate=None, chunk_rows=10000) -> dict:
    """Plan for dataset-scale CSVs (Kaggle round 1: 541,909 rows).

    Never loads the whole file: stream in chunks, aggregate, mask
    sensitive columns, stop conditions explicit. Plan only."""
    problems = []
    if row_estimate is not None:
        if isinstance(row_estimate, bool) or not isinstance(
                row_estimate, (int, float)) or not math.isfinite(
                float(row_estimate)) or row_estimate < 0:
            problems.append("row_estimate must be a finite number >= 0")
    if isinstance(chunk_rows, bool) or not isinstance(chunk_rows, int) \
            or not 100 <= chunk_rows <= 1_000_000:
        problems.append("chunk_rows must be an int between 100 and 1000000")
    if problems:
        return {"ok": False, "level": "yellow", "problems": problems,
                **_BASE}
    chunks = None
    if row_estimate is not None:
        chunks = int(math.ceil(float(row_estimate) / chunk_rows)) or 0
    return {"ok": True, "level": "green", "chunk_rows": chunk_rows,
            "estimated_chunks": chunks,
            "steps": ["read header, confirm column names with owner",
                      "stream chunk by chunk, never whole file in RAM",
                      "mask CPF/card/email/token columns before any log",
                      "aggregate counts/sums per chunk, keep running totals",
                      "skip and count malformed rows, never guess values",
                      "yellow stop if sensitive column found unmasked",
                      "owner approves any export; nothing is sent"],
            **_BASE}


def summarize_csv_lines(lines, max_rows=200000, max_columns=200) -> dict:
    """Streaming summary over an iterable of CSV text lines.

    Caps protect notebooks from huge inputs; values are counted, not
    echoed, and sensitive-looking cells are never returned."""
    if isinstance(max_rows, bool) or not isinstance(max_rows, int) \
            or max_rows < 0:
        return {"ok": False, "level": "yellow",
                "problems": ["max_rows must be an int >= 0"], **_BASE}
    if isinstance(max_columns, bool) \
            or not isinstance(max_columns, int) or max_columns < 0:
        return {"ok": False, "level": "yellow",
                "problems": ["max_columns must be an int >= 0"],
                **_BASE}
    max_columns = min(max_columns, 200)
    rows = malformed = sensitive_cells = 0
    header = None
    truncated = False
    try:
        reader = csv.reader(io.StringIO("") if lines is None else lines)
        for record in reader:
            if header is None:
                header = [_mask(c)[:80] for c in record[:max_columns]]
                continue
            if rows >= max_rows:
                truncated = True
                break
            if len(record) != len(header):
                malformed += 1
                continue
            rows += 1
            for cell in record:
                if _SENSITIVE.search(str(cell)):
                    sensitive_cells += 1
    except Exception as exc:
        return {"ok": False, "level": "yellow",
                "error": _mask(exc), **_BASE}
    return {"ok": True, "level": "yellow" if sensitive_cells else "green",
            "columns": header or [], "rows_counted": rows,
            "malformed_rows": malformed,
            "sensitive_cells_masked": sensitive_cells,
            "truncated_at_cap": truncated,
            "note": "counts only; cell values are never echoed", **_BASE}


def data_quality_check(rows, required_fields=(), max_rows=10000) -> dict:
    """Shop/school real-data hardening: missing fields, duplicates,
    non-finite numbers and sensitive values, without echoing data."""
    problems, missing, duplicates = [], {}, 0
    seen = set()
    total = 0
    if not isinstance(rows, (list, tuple)):
        return {"ok": False, "level": "yellow",
                "problems": ["rows must be a list of dicts"], **_BASE}
    if isinstance(max_rows, bool) or not isinstance(max_rows, int) \
            or max_rows < 0:
        return {"ok": False, "level": "yellow",
                "problems": ["max_rows must be an int >= 0"], **_BASE}
    if isinstance(required_fields, str) or required_fields is None:
        required_fields = (required_fields,) if required_fields else ()
    for row in rows[:max_rows]:
        if not isinstance(row, dict):
            problems.append("row is not a dict")
            continue
        total += 1
        key = tuple(sorted((str(k), _mask(v)) for k, v in row.items()))
        if key in seen:
            duplicates += 1
        seen.add(key)
        for field in required_fields or ():
            value = row.get(field)
            if value is None or (isinstance(value, str)
                                 and not value.strip()):
                missing[str(field)] = missing.get(str(field), 0) + 1
        for field, value in row.items():
            if isinstance(value, float) and not math.isfinite(value):
                problems.append("non-finite number in " + str(field))
    return {"ok": not problems and not missing, "level":
            "green" if not problems and not missing else "yellow",
            "rows_checked": total, "missing_by_field": missing,
            "duplicate_rows": duplicates,
            "problems": sorted(set(problems))[:20],
            "note": "field names and counts only; values never echoed",
            **_BASE}
