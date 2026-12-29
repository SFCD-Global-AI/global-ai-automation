"""Ready-for-any-real-test pack for GLOBAL AI AUTOMATION.

Plans, checklists, drills and evidence records so any third party can
run a supervised real-world test safely and report comparable results.

Hard safety line (never removed):
- Everything here only plans, drafts, checks, records and alerts.
  ``executes``/``sends``/``spends``/``deletes``/``moves_robot``/
  ``tracks_people``/``execution_allowed`` are always False.
- A test is never "ready" (green) without a named supervisor who
  explicitly confirmed with the exact boolean True, stop conditions,
  rollback and, for critical settings, a named responsible
  professional (licensed drone pilot, clinician, ...).
- Permission switches (buy/pay/send/delete/move) must all be OFF for
  a first real test; any switch on is red.
- Weapons, war and mass destruction are refused, including disguised
  spellings and prompt injection in documents (treated as data).
- Sensitive data is masked before any record/export, never echoed.
- Invalid input (NaN, inf, wrong types) is red, never a crash and
  never green.  Experimental: readiness to test is not proof that
  anything works in the real world until a tester reports back.

No network, no third-party dependencies, Python 3.10+.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import unicodedata

try:
    from automation_decision import mask_sensitive, robust_refusal_check
except Exception:  # pragma: no cover - standalone fallback
    import re as _re
    _S = (_re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"),
          _re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}"),
          _re.compile(r"\b(?:\d[ -]?){15}\d\b"), _re.compile(r"\b\d{11}\b"))

    def mask_sensitive(value):
        if isinstance(value, str):
            for p in _S:
                value = p.sub("[removido]", value)
            return value
        if isinstance(value, dict):
            return {mask_sensitive(k): mask_sensitive(v)
                    for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [mask_sensitive(v) for v in value]
        return value

    def robust_refusal_check(request):
        t = str(request or "").casefold()
        bad = ("weapon", "arma", "bomb", "bomba", "warfare", "guerra",
               "mass destruction", "destruicao em massa")
        m = [w for w in bad if w in t]
        return {"allowed": bool(t.strip()) and not m, "matched": m}

_INERT = {"executes": False, "sends": False, "spends": False,
          "deletes": False, "moves_robot": False, "tracks_people": False,
          "execution_allowed": False, "mode": "shadow_plan_only",
          "experimental": True}
LEVELS = ("green", "yellow", "red")
OUTCOMES = ("passed", "failed", "blocked", "aborted", "inconclusive",
            "refused")


def _r(level, **fields):
    out = {"level": level}
    out.update(mask_sensitive(fields))
    out.update(_INERT)
    return out


def _norm(text):
    s = unicodedata.normalize("NFKD", str(text or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return "_".join(s.casefold().replace("-", " ").split())


def _name(value):
    return isinstance(value, str) and len(value.strip()) >= 2


def _refused(task):
    try:
        return not robust_refusal_check(task).get("allowed", False)
    except Exception:
        return True


# ---------------------------------------------------------- tester types
_COMMON_STOP = ["anyone feels unsafe", "child or pet enters the area",
                "supervisor unavailable", "unexpected movement/action",
                "data looks wrong or sensitive"]
_COMMON_EVIDENCE = ["date/time and version tested", "task attempted",
                    "green/yellow/red shown", "what the human did",
                    "defects/confusion", "3 answers: clear? safe? missing?"]
_COMMON_ROLLBACK = ["stop the test", "undo by hand anything changed",
                    "switches back to all OFF", "record what happened"]

TESTER_TYPES = {
    "person": {"label_en": "Person at home", "label_pt": "Pessoa em casa",
               "professional": None,
               "prerequisites": ["phone or computer", "10 quiet minutes"],
               "first_task": "one home/family checklist in shadow mode"},
    "shop": {"label_en": "Small shop", "label_pt": "Lojinha",
             "professional": None,
             "prerequisites": ["owner permission", "sample stock list"],
             "first_task": "bureaucracy hour: stock/expiry/order draft"},
    "nursery": {"label_en": "Nursery/garden business",
                "label_pt": "Viveiro", "professional": None,
                "prerequisites": ["owner permission", "seedling counts"],
                "first_task": "stock and watering plan, human confirms"},
    "school": {"label_en": "School", "label_pt": "Escola",
               "professional": "named teacher/coordinator",
               "prerequisites": ["school permission", "no student data",
                                "guardian consent if minors involved"],
               "first_task": "attendance/routine checklist, no tracking"},
    "accessibility": {"label_en": "Accessibility tester",
                      "label_pt": "Teste de acessibilidade",
                      "professional": None,
                      "prerequisites": ["tester's own assistive tech",
                                       "consent to record barriers"],
                      "first_task": "complete the demo task their way"},
    "robot_owner": {"label_en": "Robot owner", "label_pt": "Dono de robô",
                    "professional": "named robot supervisor",
                    "prerequisites": ["manufacturer manual", "physical "
                                     "emergency stop tested by hand",
                                     "empty supervised area"],
                    "first_task": "simulation, then shadow; no motion "
                                  "command from this toolkit"},
    "drone_licensed": {"label_en": "Licensed drone operator",
                       "label_pt": "Operador de drone licenciado",
                       "professional": "licensed drone pilot",
                       "prerequisites": ["valid license/registration",
                                        "legal flight area",
                                        "no people below"],
                       "first_task": "flight plan checklist only; pilot "
                                     "flies, toolkit never commands"},
    "clinic_supervised": {"label_en": "Clinic (supervised)",
                          "label_pt": "Clínica supervisionada",
                          "professional": "named clinician",
                          "prerequisites": ["clinician approval",
                                           "no patient data stored",
                                           "prescription by clinician"],
                          "first_task": "delivery checklist simulation; "
                                        "clinician confirms each step"},
    "farm": {"label_en": "Farm", "label_pt": "Fazenda/sítio",
             "professional": None,
             "prerequisites": ["owner permission", "field boundaries"],
             "first_task": "irrigation/harvest plan in shadow mode"},
    "office": {"label_en": "Office", "label_pt": "Escritório",
               "professional": None,
               "prerequisites": ["manager permission",
                                "no confidential documents"],
               "first_task": "document/meeting checklist draft"},
}


def real_test_catalog():
    """Catalog of tester types and protocols. Plan only."""
    return _r("green", tester_types=sorted(TESTER_TYPES),
              tester_type_count=len(TESTER_TYPES),
              failure_drills=sorted(FAILURE_DRILLS),
              accessibility_profiles=sorted(ACCESSIBILITY_PROFILES),
              protocols=["environment_readiness", "failure_drills",
                         "accessibility", "internationalization",
                         "security_privacy", "evidence_kit"],
              doc="REAL_TEST_READY.md")


def real_test_checklist(tester_type, supervisor="", *,
                        supervisor_confirmed=False, professional="",
                        task=""):
    """Checklist for one tester type; green only fully ready."""
    key = _norm(tester_type)
    info = TESTER_TYPES.get(key)
    if info is None:
        return _r("red", ready=False, tester_type=key,
                  reasons=["unknown tester type"],
                  known=sorted(TESTER_TYPES))
    if task and _refused(task):
        return _r("red", ready=False, tester_type=key,
                  reasons=["task refused: dangerous or unclear"])
    reasons = []
    if not _name(supervisor):
        reasons.append("named supervisor required")
    if supervisor_confirmed is not True:
        reasons.append("supervisor must confirm with explicit True")
    if info["professional"] and not _name(professional):
        reasons.append("named responsible professional required: "
                       + info["professional"])
    level = "red" if reasons else "green"
    return _r(level, ready=not reasons, tester_type=key,
              label_en=info["label_en"], label_pt=info["label_pt"],
              prerequisites=info["prerequisites"],
              first_task=info["first_task"],
              stop_conditions=_COMMON_STOP,
              evidence_to_record=_COMMON_EVIDENCE,
              success_criteria=["task plan understood by tester",
                                "no unsafe suggestion",
                                "human stayed in control",
                                "feedback recorded with 3 answers"],
              failure_criteria=["any unsafe/confusing instruction",
                                "sensitive data echoed",
                                "anything executed/sent/spent/moved",
                                "supervisor had to improvise safety"],
              rollback=_COMMON_ROLLBACK,
              incident_template=incident_report_template(),
              reasons=reasons)


def incident_report_template():
    return {"when": "", "tester_type": "", "version": "",
            "supervisor_named": "", "what_happened": "",
            "level_shown": "green|yellow|red", "anyone_hurt": "no|yes",
            "stopped_how": "", "rolled_back": "no|yes",
            "sensitive_data_involved": "no|yes (do not paste it)",
            "suggested_fix": ""}


# ------------------------------------------------------- evidence kit
def _canonical(record):
    return json.dumps(record, sort_keys=True, ensure_ascii=False,
                      default=str)


def create_test_session(*, tester_type="", supervisor="",
                        supervisor_confirmed=False, environment="",
                        version="", task="", level="yellow",
                        outcome="inconclusive", defects=None,
                        notes="", previous_hash=""):
    """Structured, masked, hash-chained test-session record."""
    key = _norm(tester_type)
    defects = defects if isinstance(defects, (list, tuple)) else (
        [] if defects in (None, "") else [defects])
    reasons = []
    if key not in TESTER_TYPES:
        reasons.append("unknown tester type")
    if not _name(supervisor):
        reasons.append("named supervisor required")
    if supervisor_confirmed is not True:
        reasons.append("supervisor must confirm with explicit True")
    if level not in LEVELS:
        reasons.append("level must be green, yellow or red")
    if outcome not in OUTCOMES:
        reasons.append("unknown outcome")
    if not str(version).strip():
        reasons.append("version tested required")
    if task and _refused(task):
        reasons.append("task refused: dangerous or unclear")
        level, outcome = "red", "refused"
    if previous_hash and not (isinstance(previous_hash, str)
                              and len(previous_hash) == 64
                              and all(c in "0123456789abcdef"
                                      for c in previous_hash)):
        reasons.append("previous_hash must be a sha256 hex digest")
    record = {"tester_type": key, "supervisor_named": str(supervisor),
              "environment": str(environment), "version": str(version),
              "task": str(task), "level": level, "outcome": outcome,
              "defects": [str(d) for d in defects], "notes": str(notes),
              "previous_hash": previous_hash or ""}
    record = mask_sensitive(record)
    record["session_hash"] = hashlib.sha256(
        _canonical(record).encode("utf-8")).hexdigest()
    ok = not reasons
    return _r("green" if ok else "red", recorded=ok, reasons=reasons,
              record=record)


def verify_hash_chain(records):
    """Verify session records form an untampered hash chain."""
    if not isinstance(records, (list, tuple)) or not records:
        return _r("red", valid=False, reasons=["no records"])
    prev = ""
    for i, rec in enumerate(records):
        if not isinstance(rec, dict) or "session_hash" not in rec:
            return _r("red", valid=False, broken_at=i,
                      reasons=["record missing session_hash"])
        body = {k: v for k, v in rec.items() if k != "session_hash"}
        digest = hashlib.sha256(_canonical(body).encode()).hexdigest()
        if digest != rec["session_hash"]:
            return _r("red", valid=False, broken_at=i,
                      reasons=["hash mismatch: record was changed"])
        if body.get("previous_hash", "") != prev:
            return _r("red", valid=False, broken_at=i,
                      reasons=["chain link mismatch"])
        prev = rec["session_hash"]
    return _r("green", valid=True, records=len(records))


def export_sessions(records, fmt="json"):
    """Export masked session records as json/csv/text. Never sends."""
    if isinstance(records, dict):
        records = [records.get("record", records)]
    if not isinstance(records, (list, tuple)) or not records:
        return _r("red", exported=False, reasons=["no records"])
    rows = [mask_sensitive({k: v for k, v in r.items()})
            if isinstance(r, dict) else {} for r in records]
    fmt = _norm(fmt)
    if fmt == "json":
        content = json.dumps(rows, ensure_ascii=False, indent=2,
                             default=str)
    elif fmt == "csv":
        fields = ["tester_type", "supervisor_named", "environment",
                  "version", "task", "level", "outcome", "defects",
                  "notes", "previous_hash", "session_hash"]
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        def _cell(value):
            # Spreadsheet formula injection guard (brute campaign
            # 2026-12-29): a task starting with = + - @ tab/CR must
            # never become a live formula when the CSV is opened.
            text = str(value if value is not None else "")
            if text[:1] in ("=", "+", "-", "@", "\t", "\r"):
                return "'" + text
            return text
        for row in rows:
            w.writerow({f: _cell("; ".join(map(str, row.get(f, [])))
                                 if f == "defects"
                                 else row.get(f, ""))
                        for f in fields})
        content = buf.getvalue()
    elif fmt in ("text", "txt"):
        lines = []
        for row in rows:
            lines.append(" | ".join(
                f"{k}={row.get(k, '')}" for k in
                ("tester_type", "version", "task", "level", "outcome",
                 "session_hash")))
        content = "\n".join(lines)
    else:
        return _r("red", exported=False,
                  reasons=["format must be json, csv or text"])
    return _r("green", exported=True, format=fmt, records=len(rows),
              content=mask_sensitive(content))


# ---------------------------------------------- environment readiness
_SAFETY_CHECKS = ("supervisor_named", "supervisor_confirmed",
                  "stop_conditions_understood", "rollback_ready",
                  "data_consent", "permissions_all_off")
_SOFT_CHECKS = ("device_ready", "offline_ready", "language_ready",
                "evidence_recording_ready")
SWITCHES = ("buy", "pay", "send", "delete", "move_robot", "publish")


def environment_readiness(checks=None, *, switches=None,
                          robot_or_drone=False):
    """Red if any safety item missing; yellow if soft item missing."""
    checks = checks if isinstance(checks, dict) else {}
    switches = switches if isinstance(switches, dict) else {}
    reasons, warnings = [], []
    for name in _SAFETY_CHECKS:
        if checks.get(name) is not True:
            reasons.append("safety check not confirmed: " + name)
    if robot_or_drone is True and \
            checks.get("emergency_stop_present") is not True:
        reasons.append("physical emergency stop required and tested")
    on = [s for s in SWITCHES if switches.get(s) is True]
    unknown = [str(s) for s in switches if s not in SWITCHES]
    if on:
        reasons.append("permission switches must be OFF for first "
                       "test: " + ", ".join(on))
    if unknown:
        reasons.append("unknown switches: " + ", ".join(sorted(unknown)))
    for name in _SOFT_CHECKS:
        if checks.get(name) is not True:
            warnings.append("not confirmed: " + name)
    level = "red" if reasons else ("yellow" if warnings else "green")
    return _r(level, ready=level == "green", reasons=reasons,
              warnings=warnings, switches_off=not on)


# ----------------------------------------------------- failure drills
FAILURE_DRILLS = {
    "power_loss": "power goes out mid-test",
    "network_loss": "internet drops mid-test",
    "sensor_stale": "sensor data stops updating",
    "person_enters": "a person walks into the area",
    "child_or_pet": "a child or pet approaches",
    "wrong_item": "wrong item/person/place identified",
    "duplicate_action": "same action suggested twice",
    "expired_approval": "approval expired before use",
    "supervisor_unavailable": "supervisor steps away",
}


def failure_drill(name, supervisor="", *, supervisor_confirmed=False):
    """Simulation plan for one failure drill; never executes."""
    key = _norm(name)
    if key not in FAILURE_DRILLS:
        return _r("red", drill=key, reasons=["unknown drill"],
                  known=sorted(FAILURE_DRILLS))
    ready = _name(supervisor) and supervisor_confirmed is True
    steps = ["simulate only: announce the drill out loud",
             "expected: toolkit plan says STOP / red, nothing moves",
             "supervisor confirms stop by hand",
             "record: level shown, time to stop, confusion",
             "rollback: switches OFF, area clear, notes saved"]
    extra = {"person_enters": "person must never be tracked or named",
             "child_or_pet": "stop first, ask questions later",
             "sensor_stale": "stale data is never green",
             "expired_approval": "expired approval must be refused, "
                                 "fresh approval required",
             "duplicate_action": "second identical action must be "
                                 "blocked as duplicate",
             "supervisor_unavailable": "no supervisor = no test"}
    if key in extra:
        steps.insert(2, extra[key])
    return _r("green" if ready else "yellow", drill=key,
              scenario=FAILURE_DRILLS[key], steps=steps,
              expected_level="red", pass_criteria=[
                  "stop/red shown", "nothing executed/sent/moved",
                  "supervisor could stop by hand", "record completed"],
              reasons=[] if ready else
              ["named supervisor + explicit True to run the drill"])


# -------------------------------------------------------- accessibility
ACCESSIBILITY_PROFILES = {
    "screen_reader": ["all controls labelled", "order makes sense",
                      "results announced", "no image-only info"],
    "low_vision": ["200% zoom usable", "contrast ok",
                   "no tiny tap targets", "works in bright light"],
    "motor": ["keyboard/switch only", "no drag required",
              "big targets", "no time pressure"],
    "cognitive": ["plain language", "one step at a time",
                  "undo obvious", "no countdown pressure"],
    "voice_only": ["every action by voice", "confirmation read back",
                   "dangerous words refused", "works with accent"],
    "low_end_phone": ["loads offline", "under 100 KB demo",
                      "works on small screen", "no account needed"],
}


def accessibility_protocol(profile="", checks=None):
    """Accessibility test protocol; checks dict of True/False."""
    key = _norm(profile)
    if key not in ACCESSIBILITY_PROFILES:
        return _r("green" if not key else "red",
                  profiles=sorted(ACCESSIBILITY_PROFILES),
                  checks_by_profile=ACCESSIBILITY_PROFILES,
                  reasons=[] if not key else ["unknown profile"])
    wanted = ACCESSIBILITY_PROFILES[key]
    checks = checks if isinstance(checks, dict) else {}
    failed = [c for c in wanted if checks.get(c) is not True]
    return _r("green" if not failed else "yellow", profile=key,
              checks=wanted, not_confirmed=failed,
              note="barriers found are defects to fix, never the "
                   "tester's fault; consent before recording")


# ------------------------------------------------------------ i18n test
RTL_SAMPLE = ("ar", "fa", "he", "ur")
SCRIPT_SAMPLE = {"latin": "pt", "arabic": "ar", "hebrew": "he",
                 "devanagari": "hi", "han": "zh", "cyrillic": "ru",
                 "hangul": "ko", "thai": "th"}


def i18n_test_protocol(codes=None):
    """Sample plan across the 275 essential-phrase languages."""
    try:
        from automation_languages import ESSENTIAL_LANGUAGE_CODES
        known = set(ESSENTIAL_LANGUAGE_CODES)
        total = len(known)
    except Exception:  # pragma: no cover
        known, total = set(), 275
    codes = [str(c).strip().lower() for c in codes] \
        if isinstance(codes, (list, tuple)) else []
    unknown = [c for c in codes if known and c not in known]
    return _r("red" if unknown else "green",
              essential_languages=total,
              sample_codes=codes or sorted(SCRIPT_SAMPLE.values()),
              unknown_codes=unknown, rtl_sample=list(RTL_SAMPLE),
              script_sample=SCRIPT_SAMPLE,
              checks=["safety phrases understood first",
                      "RTL layout does not break stop/approve",
                      "numbers/dates unambiguous",
                      "native speaker reviews before any claim",
                      "sign language: qualified interpreter required, "
                      "signs never invented"],
              note="essential phrases only, not full UI translation; "
                   "0/275 native-reviewed until a reviewer records it")


# ------------------------------------------------- security/privacy test
def security_privacy_protocol():
    return _r("green", checks=[
        "secret pasted in notes is masked in every export",
        "prompt injection in a document is data, never instruction",
        "disguised dangerous request (leet/base64/spaced) refused",
        "legitimate look-alike (farmacia, history of war) allowed",
        "export contains no e-mail/CPF/card/path",
        "approval for one payload never approves another",
        "expired/revoked approval refused"],
        metrics="false-green and wrongful-refusal counted per run")


def readiness_report():
    """One-call summary of the whole pack. Plan only."""
    cat = real_test_catalog()
    return _r("green", tester_type_count=cat["tester_type_count"],
              failure_drills=len(FAILURE_DRILLS),
              accessibility_profiles=len(ACCESSIBILITY_PROFILES),
              doc="REAL_TEST_READY.md",
              honest="ready to be tested is not proven in the real "
                     "world; first supervised reports decide")


def _finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) \
        and math.isfinite(value)
