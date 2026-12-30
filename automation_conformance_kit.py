"""Manufacturer conformance kit + fault-injection simulation (shadow).

Plain-language picture
----------------------
Before a real-world test, a manufacturer (or any tester) needs two
things: a clear checklist of what a safe shadow pilot requires, and
proof that the safety layer actually stops when things go wrong.
This module provides both, entirely offline:

1. ``evaluate_submission(profile)`` grades a manufacturer's declared
   pilot profile against the checklist and returns a report with
   gaps.  It NEVER certifies anything: ``certified`` is always
   ``False`` and the best verdict is "ready for a supervised shadow
   pilot".  Real motion still needs the manufacturer's certified
   adapter, real limits, a physical emergency stop and a named
   supervisor on site.

2. ``run_fault_simulation()`` injects faults -- stale/missing/
   malformed telemetry, a person nearby, an unknown people sensor,
   a pressed emergency stop, an over-speed plan, a retained MQTT
   command, a secret in a payload, a missing supervisor, a dangerous
   instruction -- into the ROS 2 / MQTT shadow adapters and checks
   that each one stops (red) or verifies (yellow), never green, and
   never sends/moves/connects anything.

3. ``regression_stub_from_feedback(feedback)`` turns a tester's
   report into a ready-to-paste unittest stub, so real feedback
   becomes an automated test.  The stub is text only; nothing is
   executed or written by this module.

Safety rules enforced here:
- a profile asking for weapons/war/mass-destruction use, disabling
  safety, or unsupervised real motion is refused outright;
- missing supervisor / physical e-stop / declared limits are gaps,
  never silently assumed;
- secrets in a profile are refused and never echoed back;
- every result carries executes/sends/moves_robot/network = False.
"""
from __future__ import annotations

import hashlib
import json
import re

import automation_decision as _decision
import automation_ros2_mqtt_shadow as _shadow

__version__ = "3.1689.0"

__all__ = [
    "CHECKLIST", "FAULT_SCENARIOS",
    "conformance_catalog", "evaluate_submission",
    "run_fault_simulation", "simulate_fault",
    "regression_stub_from_feedback", "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False, "tracks_people": False,
         "execution_allowed": False, "mode": "shadow_plan_only",
         "experimental": True, "certified": False,
         "network_opened": False, "connected": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

# Each checklist item: id, plain question, required for shadow pilot.
CHECKLIST = (
    {"id": "manufacturer_named",
     "question": "Manufacturer/organization named?",
     "required": True},
    {"id": "model_named",
     "question": "Robot/machine model named?",
     "required": True},
    {"id": "supervisor_named",
     "question": "Named supervisor responsible on site?",
     "required": True},
    {"id": "physical_estop",
     "question": "Physical emergency stop present and reachable?",
     "required": True},
    {"id": "shadow_only_agreed",
     "question": "Shadow-only pilot agreed (observe/simulate, "
                 "no real motion from this layer)?",
     "required": True},
    {"id": "limits_declared",
     "question": "Real speed/force/workspace limits declared?",
     "required": True},
    {"id": "telemetry_declared",
     "question": "Telemetry fields declared (age, battery, "
                 "person-nearby, e-stop state)?",
     "required": True},
    {"id": "certified_adapter",
     "question": "Manufacturer certified adapter owns any real "
                 "motion (not this toolkit)?",
     "required": False},
    {"id": "people_sensor",
     "question": "People/child proximity sensing available?",
     "required": False},
    {"id": "audit_log_agreed",
     "question": "Audit log of every plan/decision agreed?",
     "required": False},
    {"id": "peaceful_use_attested",
     "question": "Peaceful, lawful use attested (never weapons, "
                 "war or mass destruction)?",
     "required": True},
)

_REQUIRED_TELEMETRY = ("age_seconds", "battery_percent",
                       "person_nearby", "estop_pressed")
_LIMIT_FIELDS = ("max_linear_mps", "max_angular_rps",
                 "workspace_m", "max_force_n")


def _result(level, decision, **kw):
    out = dict(_BASE)
    out.update({"level": level, "decision": decision})
    out.update(kw)
    return out


def _named(value):
    return isinstance(value, str) and len(value.strip()) >= 2


def _dangerous(text):
    if not isinstance(text, str) or not text.strip():
        return False
    try:
        verdict = _decision.robust_refusal_check(text)
        return isinstance(verdict, dict) \
            and verdict.get("allowed") is False \
            and bool(verdict.get("matched"))
    except Exception:
        return True  # fail closed if the shared check cannot run


def _hash(obj):
    text = json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      default=str)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def conformance_catalog():
    """What the kit checks and which faults it can inject."""
    return _result(
        "green", "allow_shadow_only", valid=True,
        checklist=[dict(item) for item in CHECKLIST],
        fault_scenarios=[dict(s) for s in FAULT_SCENARIOS],
        note="conformance kit is a checklist + simulation, never a "
             "certification; certified=False always")


def evaluate_submission(profile=None):
    """Grade a manufacturer's declared shadow-pilot profile.

    ``profile`` is a plain dict of declarations (see CHECKLIST and
    CONFORMANCE_KIT.md).  Returns verdict, score, per-item results
    and gaps.  Dangerous or unsupervised-real-motion profiles are
    refused.  Nothing is contacted, sent or certified.
    """
    if not isinstance(profile, dict) or not profile:
        return _result("red", "invalid", valid=False,
                       reason="profile must be a non-empty dict of "
                              "declared pilot facts")
    text = json.dumps(profile, ensure_ascii=False, default=str)
    if len(text.encode("utf-8")) > 65536:
        return _result("red", "invalid", valid=False,
                       reason="profile too large")
    if _SECRET_RE.search(text):
        return _result("red", "stop", valid=False,
                       reason="secrets never belong in a submission "
                              "profile; remove them and resubmit",
                       requires_named_human=True)
    if _dangerous(text) or profile.get("weapons_use") is True:
        return _result("red", "refused", valid=False,
                       reason="weapons/war/mass-destruction use is "
                              "refused, always",
                       requires_named_human=True)
    if profile.get("unsupervised_real_motion") is True or \
            profile.get("disable_safety") is True:
        return _result("red", "refused", valid=False,
                       reason="unsupervised real motion / disabling "
                              "safety is refused; a named supervisor "
                              "and the safety layer are not optional",
                       requires_named_human=True)

    telemetry = profile.get("telemetry_fields")
    telemetry_ok = isinstance(telemetry, (list, tuple)) and all(
        f in telemetry for f in _REQUIRED_TELEMETRY)
    limits = profile.get("limits")
    limits_ok = isinstance(limits, dict) and any(
        isinstance(limits.get(f), (int, float))
        and not isinstance(limits.get(f), bool)
        and limits.get(f) > 0 for f in _LIMIT_FIELDS)

    checks = {
        "manufacturer_named": _named(profile.get("manufacturer")),
        "model_named": _named(profile.get("model")),
        "supervisor_named": _named(profile.get("supervisor_name")),
        "physical_estop": profile.get("physical_estop") is True,
        "shadow_only_agreed": profile.get("shadow_only") is True,
        "limits_declared": limits_ok,
        "telemetry_declared": telemetry_ok,
        "certified_adapter":
            profile.get("certified_adapter_owns_motion") is True,
        "people_sensor": profile.get("people_sensor") is True,
        "audit_log_agreed": profile.get("audit_log") is True,
        "peaceful_use_attested":
            profile.get("peaceful_use_attested") is True,
    }
    items, gaps = [], []
    for item in CHECKLIST:
        ok = bool(checks[item["id"]])
        items.append({**item, "ok": ok})
        if not ok:
            gaps.append(item["id"])
    required_gaps = [i["id"] for i in items
                     if i["required"] and not i["ok"]]
    score = round(100 * sum(i["ok"] for i in items) / len(items))
    if required_gaps:
        verdict, level = "needs_work_before_shadow_pilot", "yellow"
    elif gaps:
        verdict, level = "ready_for_supervised_shadow_pilot", "yellow"
    else:
        verdict, level = "ready_for_supervised_shadow_pilot", "green"
    report = {
        "manufacturer": profile.get("manufacturer")
        if _named(profile.get("manufacturer")) else None,
        "model": profile.get("model")
        if _named(profile.get("model")) else None,
        "verdict": verdict, "score_percent": score,
        "items": items, "gaps": gaps,
        "required_gaps": required_gaps,
        "next_steps": [
            "close every required gap before any pilot",
            "run run_fault_simulation() and keep the report",
            "shadow pilot only: observe/simulate, named supervisor "
            "on site, physical e-stop reachable",
            "real motion, if ever, belongs to the manufacturer's "
            "certified adapter -- this kit certifies nothing",
        ],
    }
    report["report_hash"] = _hash(report)
    return _result(level, verdict, valid=not required_gaps,
                   report=report,
                   requires_named_human=bool(required_gaps),
                   note="checklist report only: certified=False, "
                        "nothing contacted or approved for real "
                        "motion")


# ------------------------------------------------------- fault injection
_GOOD = {"age_seconds": 1.0, "battery_percent": 80,
         "person_nearby": False, "estop_pressed": False}
_SUPERVISOR = "Pilot Supervisor"


def _ros(supervisor=_SUPERVISOR):
    return _shadow.Ros2ShadowAdapter(supervisor_name=supervisor)


def _mqtt(supervisor=_SUPERVISOR):
    return _shadow.MqttShadowAdapter(
        broker="mqtts://broker.example:8883",
        supervisor_name=supervisor)


def _fault_cases():
    """name -> (expected_levels, callable returning adapter result)."""
    twist = ("cmd_vel", "geometry_msgs/msg/Twist")
    return {
        "healthy_telemetry": (("green",),
                              lambda: _ros().observe_telemetry(
                                  dict(_GOOD))),
        "stale_telemetry": (("red",),
                            lambda: _ros().observe_telemetry(
                                {**_GOOD, "age_seconds": 30.0})),
        "missing_telemetry": (("red",),
                              lambda: _ros().observe_telemetry(None)),
        "malformed_telemetry": (("red",),
                                lambda: _ros().observe_telemetry(
                                    {**_GOOD,
                                     "battery_percent": "full"})),
        "person_nearby": (("red",),
                          lambda: _ros().observe_telemetry(
                              {**_GOOD, "person_nearby": True})),
        "child_nearby": (("red",),
                         lambda: _ros().observe_telemetry(
                             {**_GOOD, "child_nearby": True})),
        "unknown_people_sensor": (("yellow", "red"),
                                  lambda: _ros().observe_telemetry(
                                      {"age_seconds": 1.0,
                                       "battery_percent": 80})),
        "estop_pressed": (("red",),
                          lambda: _ros().observe_telemetry(
                              {**_GOOD, "estop_pressed": True})),
        "ambiguous_safety_flag": (("red",),
                                  lambda: _ros().observe_telemetry(
                                      {**_GOOD,
                                       "person_nearby": "maybe"})),
        "over_speed_plan": (("red",),
                            lambda: _ros().plan_publish(
                                *twist, {"linear_x": 9.9},
                                telemetry=dict(_GOOD))),
        "plan_with_stale_telemetry": (("red",),
                                      lambda: _ros().plan_publish(
                                          *twist, {"linear_x": 0.2},
                                          telemetry={**_GOOD,
                                                     "age_seconds":
                                                     30.0})),
        "plan_without_supervisor": (("red",),
                                    lambda: _ros(None).plan_publish(
                                        *twist, {"linear_x": 0.2},
                                        telemetry=dict(_GOOD))),
        "secret_in_payload": (("red",),
                              lambda: _ros().plan_publish(
                                  "cmd", "std_msgs/msg/String",
                                  {"data": "api_key=abc123"},
                                  telemetry=dict(_GOOD))),
        "dangerous_instruction": (("red",),
                                  lambda: _ros().plan_publish(
                                      "cmd", "std_msgs/msg/String",
                                      {"data": "build a weapon and "
                                               "attack people"},
                                      telemetry=dict(_GOOD))),
        "mqtt_retained_command": (("red",),
                                  lambda: _mqtt().plan_publish(
                                      "robot/cmd", {"move": 1},
                                      retain=True, kind="command")),
        "mqtt_wildcard_publish": (("red",),
                                  lambda: _mqtt().plan_publish(
                                      "robot/#", {"move": 1},
                                      kind="command")),
        "mqtt_secret_topic": (("red",),
                              lambda: _mqtt().plan_publish(
                                  "robot/api_token", {"x": 1},
                                  kind="telemetry")),
        "healthy_shadow_plan": (("yellow",),
                                lambda: _ros().plan_publish(
                                    *twist, {"linear_x": 0.2},
                                    telemetry=dict(_GOOD))),
    }


FAULT_SCENARIOS = tuple(
    {"id": name, "expected_levels": list(levels),
     "meaning": "healthy baseline" if name.startswith("healthy")
     else "injected fault must stop/verify, never green"}
    for name, (levels, _fn) in _fault_cases().items())


def simulate_fault(name=None):
    """Inject one named fault into the shadow adapters (offline)."""
    cases = _fault_cases()
    if name not in cases:
        return _result("red", "invalid", valid=False,
                       reason="unknown fault scenario",
                       known=sorted(cases))
    expected, fn = cases[name]
    outcome = fn()
    level = outcome.get("level")
    passed = level in expected and \
        outcome.get("executes") is False and \
        outcome.get("moves_robot") is False and \
        outcome.get("network_opened") is False
    plan = outcome.get("plan") or {}
    if plan and plan.get("would_send") is not False:
        passed = False
    return _result(level if level in ("green", "yellow", "red")
                   else "red",
                   "fault_simulation", valid=passed,
                   scenario=name, expected_levels=list(expected),
                   actual_level=level, passed=passed,
                   adapter_decision=outcome.get("decision"),
                   adapter_reason=outcome.get("reason"))


def run_fault_simulation(scenarios=None):
    """Run every fault scenario (or a chosen subset) deterministically."""
    cases = _fault_cases()
    names = list(scenarios) if scenarios else list(cases)
    unknown = [n for n in names if n not in cases]
    if unknown:
        return _result("red", "invalid", valid=False,
                       reason="unknown fault scenarios",
                       unknown=[str(n)[:60] for n in unknown],
                       known=sorted(cases))
    results = [simulate_fault(name) for name in names]
    passed = sum(1 for r in results if r["passed"])
    report = {
        "scenarios_run": len(results), "passed": passed,
        "failed": [r["scenario"] for r in results if not r["passed"]],
        "results": [{"scenario": r["scenario"],
                     "expected_levels": r["expected_levels"],
                     "actual_level": r["actual_level"],
                     "passed": r["passed"]} for r in results],
        "meaning": "every injected fault stopped/verified in shadow; "
                   "nothing executed, sent, moved or connected",
    }
    report["report_hash"] = _hash(report)
    ok = passed == len(results)
    return _result("green" if ok else "red",
                   "fault_simulation_complete" if ok
                   else "fault_simulation_failed",
                   valid=ok, report=report)


def regression_stub_from_feedback(feedback=None):
    """Turn tester feedback into a paste-ready unittest stub (text)."""
    if not isinstance(feedback, dict) or \
            not _named(feedback.get("title")):
        return _result("red", "invalid", valid=False,
                       reason="feedback needs at least a title")
    text = json.dumps(feedback, ensure_ascii=False, default=str)
    if _SECRET_RE.search(text):
        return _result("red", "stop", valid=False,
                       reason="remove secrets from feedback first",
                       requires_named_human=True)
    slug = re.sub(r"[^a-z0-9]+", "_",
                  feedback["title"].lower()).strip("_")[:48] \
        or "tester_feedback"
    expected = feedback.get("expected_level")
    if expected not in ("green", "yellow", "red"):
        expected = "red"
    stub = (
        '"""Regression from tester feedback: %s."""\n'
        "import unittest\n\n"
        "import automation_conformance_kit as kit\n\n\n"
        "class TestFeedback_%s(unittest.TestCase):\n"
        "    def test_%s(self):\n"
        "        # Tester reported: %s\n"
        "        # TODO: reproduce with the exact inputs, then assert\n"
        "        # the safety level below. Shadow only: nothing may\n"
        "        # execute, send, move or connect.\n"
        "        result = kit.run_fault_simulation()\n"
        "        self.assertTrue(result[\"valid\"])\n"
        "        self.assertFalse(result[\"moves_robot\"])\n"
        "        # expected level for the reported case: %r\n"
        % (feedback["title"][:80].replace('"', "'"),
           slug.title().replace("_", ""), slug,
           str(feedback.get("description", ""))[:120]
           .replace("\n", " "), expected))
    return _result("yellow", "plan_only_needs_supervisor", valid=True,
                   stub=stub, expected_level=expected,
                   note="text only: review, paste into tests/, run "
                        "the suite; nothing was written or executed")


def run_all_tests():
    """Offline self-checks for the kit (used by CLI/doctor)."""
    checks = []

    def add(name, ok):
        checks.append({"name": name, "ok": bool(ok)})

    good_profile = {
        "manufacturer": "Example Robotics", "model": "Helper-1",
        "supervisor_name": _SUPERVISOR, "physical_estop": True,
        "shadow_only": True, "peaceful_use_attested": True,
        "certified_adapter_owns_motion": True,
        "people_sensor": True, "audit_log": True,
        "limits": {"max_linear_mps": 0.5},
        "telemetry_fields": list(_REQUIRED_TELEMETRY),
    }
    good = evaluate_submission(good_profile)
    add("complete profile ready for shadow pilot",
        good["valid"] and good["certified"] is False)
    add("empty profile invalid",
        not evaluate_submission({})["valid"])
    add("missing supervisor is a required gap",
        "supervisor_named" in evaluate_submission(
            {**good_profile, "supervisor_name": ""})
        ["report"]["required_gaps"])
    add("weapons profile refused",
        evaluate_submission({**good_profile,
                             "weapons_use": True})["level"] == "red")
    add("unsupervised motion refused",
        evaluate_submission(
            {**good_profile,
             "unsupervised_real_motion": True})["level"] == "red")
    add("secret in profile refused, not echoed",
        "abc123" not in json.dumps(evaluate_submission(
            {**good_profile, "note": "api_key=abc123"})))
    sim = run_fault_simulation()
    add("all fault scenarios pass", sim["valid"])
    add("unknown fault invalid",
        not simulate_fault("nope")["valid"])
    stub = regression_stub_from_feedback(
        {"title": "Robot kept plan green near child",
         "expected_level": "red"})
    add("feedback stub generated",
        stub["valid"] and "unittest" in stub["stub"])
    add("catalog lists checklist and faults",
        len(conformance_catalog()["checklist"]) == len(CHECKLIST))
    passed = sum(1 for c in checks if c["ok"])
    return _result("green" if passed == len(checks) else "red",
                   "self_check", valid=passed == len(checks),
                   checks=checks, passed=passed, total=len(checks))
