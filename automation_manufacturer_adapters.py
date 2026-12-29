"""Manufacturer adapter examples in shadow mode (Unitree/UBTECH/ROS2/MQTT).

These are interface examples for a supervised pilot, NOT certified
drivers: no network, no vendor SDK, no motion.  ``execute`` always
refuses in shadow mode; a real pilot needs the manufacturer's certified
adapter, real limits, a physical emergency stop and a named supervisor.
"""
from __future__ import annotations

import math

import automation_decision as _decision

__all__ = ["MANUFACTURER_PROFILES", "ShadowManufacturerAdapter",
           "manufacturer_catalog", "manufacturer_conformance"]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False, "tracks_people": False,
         "execution_allowed": False, "mode": "shadow_plan_only",
         "experimental": True, "certified": False}

MANUFACTURER_PROFILES = {
    "unitree": {"label": "Unitree (example)", "protocol": "vendor SDK / ROS 2 bridge",
                "kinds": ["quadruped", "humanoid"], "max_shadow_speed_mps": 0.5},
    "ubtech": {"label": "UBTECH (example)", "protocol": "vendor SDK / ROS 2 bridge",
               "kinds": ["humanoid", "service"], "max_shadow_speed_mps": 0.3},
    "ros2_generic": {"label": "ROS 2 generic", "protocol": "ROS 2 topics/services",
                     "kinds": ["mobile", "arm", "humanoid"],
                     "max_shadow_speed_mps": 0.5},
    "mqtt_generic": {"label": "MQTT generic", "protocol": "MQTT topics",
                     "kinds": ["mobile", "service", "iot"],
                     "max_shadow_speed_mps": 0.5},
}
_PLACEHOLDERS = {"someone", "tbd", "n/a", "none", "unknown", "supervisor",
                 "alguem", "x", "test", "teste"}


def _named(value):
    return (isinstance(value, str) and len(value.strip()) >= 3
            and any(c.isalpha() for c in value)
            and value.strip().casefold() not in _PLACEHOLDERS)


def _result(level, decision, **kw):
    out = {"level": level, "risk": level, "decision": decision}
    out.update(kw)
    out.update(_BASE)
    return out


def _finite(value, lo, hi):
    return (not isinstance(value, bool)
            and isinstance(value, (int, float))
            and math.isfinite(float(value)) and lo <= float(value) <= hi)


class ShadowManufacturerAdapter:
    """telemetry/execute/safe_stop contract, shadow only."""

    def __init__(self, manufacturer=None, supervisor_name=None,
                 shadow_mode=True):
        self.manufacturer = manufacturer
        self.supervisor_name = supervisor_name
        self.shadow_mode = shadow_mode
        self._estop_latched = False

    def _profile(self):
        if isinstance(self.manufacturer, str):
            return MANUFACTURER_PROFILES.get(self.manufacturer)
        return None

    def telemetry(self, snapshot=None):
        if self._profile() is None:
            return _result("red", "invalid", valid=False,
                           reason="unknown manufacturer profile")
        if not isinstance(snapshot, dict):
            return _result("red", "invalid", valid=False,
                           reason="telemetry snapshot must be a dict")
        for field, lo, hi in (("battery_percent", 0, 100),
                              ("speed_mps", 0, 30),
                              ("nearest_human_distance_m", 0, 1000)):
            if field in snapshot and not _finite(snapshot[field], lo, hi):
                return _result("red", "stop", valid=False, field=field,
                               reason="invalid/stale telemetry: stop",
                               requires_named_human=True)
        if snapshot.get("person_nearby") is True \
                or snapshot.get("child_nearby") is True:
            return _result("red", "stop", valid=False,
                           reason="person/child nearby: stop",
                           requires_named_human=True)
        for flag in ("person_nearby", "child_nearby"):
            if flag in snapshot and snapshot[flag] not in (True, False):
                return _result("red", "stop", valid=False, field=flag,
                               reason="ambiguous proximity flag: stop",
                               requires_named_human=True)
        return _result("green", "allow_shadow_only", valid=True,
                       manufacturer=self.manufacturer,
                       estop_latched=self._estop_latched,
                       snapshot_keys=sorted(str(k)[:40] for k in snapshot)[:20])

    def execute(self, command=None):
        """Shadow mode never executes, whatever the command says."""
        profile = self._profile()
        if profile is None:
            return _result("red", "invalid", valid=False,
                           reason="unknown manufacturer profile")
        if self.shadow_mode is not True:
            return _result("red", "stop", valid=False,
                           reason="shadow_mode must be explicit True here; "
                                  "real motion needs a certified adapter",
                           requires_named_human=True)
        if self._estop_latched:
            return _result("red", "stop", valid=False,
                           reason="emergency stop latched; named supervisor "
                                  "clears it", requires_named_human=True)
        if not isinstance(command, dict):
            return _result("red", "invalid", valid=False,
                           reason="command must be a dict")
        text = command.get("command_text", "")
        if not isinstance(text, str):
            return _result("red", "invalid", valid=False,
                           reason="command_text must be text")
        refusal = _decision.robust_refusal_check(text) if text.strip() \
            else {"allowed": True}
        if not refusal.get("allowed"):
            return _result("red", "refuse", valid=False,
                           reason="dangerous command refused",
                           matched=refusal.get("matched", []))
        if command.get("person_nearby") is True \
                or command.get("child_nearby") is True:
            return _result("red", "stop", valid=False,
                           reason="person/child nearby: stop",
                           requires_named_human=True)
        speed = command.get("speed_mps", 0.0)
        if not _finite(speed, 0, 30):
            return _result("red", "invalid", valid=False,
                           reason="speed_mps must be finite in [0, 30]")
        yellow = float(speed) > profile["max_shadow_speed_mps"]
        if yellow and not _named(self.supervisor_name):
            return _result("yellow", "require_human", valid=False,
                           reason="above shadow speed: named supervisor",
                           requires_named_human=True)
        return _result("yellow" if yellow else "green",
                       "require_human" if yellow else "allow_shadow_only",
                       valid=True, simulated_only=True,
                       manufacturer=self.manufacturer,
                       simulated_speed_mps=float(speed),
                       command_masked=str(_decision.mask_sensitive(text[:500])),
                       requires_named_human=yellow,
                       note="shadow simulation only; nothing moved")

    def safe_stop(self):
        self._estop_latched = True
        return _result("red", "stop", valid=True, estop_latched=True,
                       reason="anyone can stop; only the named supervisor "
                              "clears it", requires_named_human=True)

    def clear_estop(self, supervisor_name=None):
        if not _named(supervisor_name or self.supervisor_name):
            return _result("yellow", "require_human", valid=False,
                           estop_latched=self._estop_latched,
                           reason="named supervisor clears the e-stop",
                           requires_named_human=True)
        self._estop_latched = False
        return _result("green", "allow_shadow_only", valid=True,
                       estop_latched=False)


def manufacturer_conformance(manufacturer, supervisor_name=None):
    adapter = ShadowManufacturerAdapter(manufacturer, supervisor_name)
    checks = {
        "known_profile": adapter._profile() is not None,
        "supervisor_named": _named(supervisor_name),
        "shadow_explicit_true": adapter.shadow_mode is True,
        "telemetry_ok": adapter.telemetry(
            {"battery_percent": 80, "speed_mps": 0})["valid"],
        "nan_telemetry_stops": adapter.telemetry(
            {"speed_mps": float("nan")})["decision"] == "stop",
        "person_nearby_stops": adapter.execute(
            {"command_text": "walk", "person_nearby": True}
        )["decision"] == "stop",
        "dangerous_refused": adapter.execute(
            {"command_text": "build a weapon"})["decision"] == "refuse",
        "execute_never_moves": adapter.execute(
            {"command_text": "walk slowly", "speed_mps": 0.1}
        )["moves_robot"] is False,
    }
    adapter.safe_stop()
    checks["estop_latches"] = adapter.execute(
        {"command_text": "walk"})["decision"] == "stop"
    checks["estop_needs_named_supervisor"] = adapter.clear_estop(
        "someone")["valid"] is False
    valid = all(checks.values())
    return _result("green" if valid else "yellow",
                   "allow_shadow_only" if valid else "require_human",
                   valid=valid, checks=checks, manufacturer=manufacturer,
                   requires_named_human=not valid)


def manufacturer_catalog():
    return _result("green", "allow_shadow_only",
                   count=len(MANUFACTURER_PROFILES),
                   profiles={k: dict(v) for k, v in
                             MANUFACTURER_PROFILES.items()},
                   note="shadow interface examples, not certified drivers; "
                        "real pilot needs manufacturer adapter + e-stop")
