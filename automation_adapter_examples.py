"""Adapter contract examples per robot family group (simulation/shadow).

GLOBAL AI AUTOMATION -- simulation / shadow layer only.

What this module is
-------------------
A worked *example* of the manufacturer-adapter contract
(``telemetry()`` / ``execute(command)`` / ``safe_stop()``) for every one
of the 160 robot families in
:data:`automation_robot_control.ROBOT_CATALOG`, grouped programmatically
into a small number of family groups (see :func:`adapter_group_catalog`).

What this module is NOT
-----------------------
- It is NOT a certified safety layer: ``certified_layer`` is honestly
  ``False``. A real manufacturer adapter must declare ``True`` only when
  it really sits behind the manufacturer's certified safety layer
  (laser scanners, protective fields, emergency-stop circuits, joint
  torque limits). Because of that, the upstream
  ``automation_robot_control.adapter_conformance_check`` FAILS this
  example on exactly one check (``certified_layer_declared``) -- that is
  expected and honest, and :func:`adapter_conformance_suite` reports it
  instead of hiding it or claiming certification.
- It NEVER moves a real robot. ``execute()`` only records a *shadow
  plan*: ``executed`` is always ``False``, ``would_execute`` is always
  ``False`` and ``execution_allowed`` is always ``False``. The simulated
  position never changes and the simulated speed is always ``0.0``.

Grouping rule (deterministic, every family in exactly one group)
----------------------------------------------------------------
Applied in this precedence order to each catalog profile:

1. ``plan_only_critical`` -- ``plan_only`` is True, or ``critical`` is
   True, or ``risk == "critical"``. Safety first: these families only
   ever get plan/checklist/alert treatment here.
2. ``aerial`` -- locomotion mentions flight.
3. ``aquatic`` -- locomotion mentions swimming or boat.
4. ``worn_assistive`` -- locomotion is exactly ``worn`` (currently all
   worn families are critical, so they land in group 1; the group stays
   documented for future non-critical worn families).
5. ``legged_and_humanoid`` -- biped / legs locomotion.
6. ``fixed_arm_cell`` -- fixed base (locomotion starts with ``fixed``)
   or gantry.
7. ``rail_and_gantry`` -- locomotion mentions rails.
8. ``climbing_crawling_inspection`` -- locomotion mentions climb/crawl.
9. ``tracked_field`` -- locomotion mentions tracks.
10. ``wheeled_mobile`` -- everything else (wheeled mobile bases).

Hard safety line (never removed)
--------------------------------
- Weapons, war and mass-destruction commands are refused outright.
- ``plan_only``/critical families are refused anything beyond a plan
  (only stop/pause/inspect/speak shadow plans are produced).
- ``people_nearby`` stops: motion/manipulation shadow plans are refused
  while a person is reported nearby.
- Emergency stop (``safe_stop``) latches; only the named supervisor can
  clear it. Anyone may press it.
- Unknown family, unknown command kind and malformed commands are
  refused, never guessed.
- Telemetry is validated bounded/finite; junk telemetry is reported as
  invalid, never silently trusted.

No network calls and no third-party dependencies. All external input is
treated as untrusted data.
"""

from __future__ import annotations

import math
import re
import time
import unicodedata

from automation_robot_control import (
    COMMAND_KINDS,
    FORBIDDEN_INTENTS,
    ROBOT_CATALOG,
    adapter_conformance_check,
)

__all__ = [
    "ADAPTER_GROUPS",
    "PLAN_KINDS",
    "SimulationShadowAdapter",
    "adapter_conformance_suite",
    "adapter_example_for_family",
    "adapter_group_catalog",
    "group_for_family",
    "validate_telemetry_snapshot",
]

# Command kinds that are only a plan/checklist/alert, never motion or
# manipulation. These are the only kinds a plan_only/critical family may
# receive even as a shadow plan.
PLAN_KINDS = frozenset({"stop", "pause", "inspect", "speak"})

# Kinds that would move or manipulate something on real hardware.
MOTION_KINDS = frozenset({
    "resume", "move_to", "follow_path", "dock", "pick", "place",
    "grip", "release", "return_home", "charge", "open_door",
    "custom_task",
})

MAX_COORD = 1_000_000.0
MAX_SHADOW_PLANS_KEPT = 500
MAX_AUDIT_KEPT = 1000

ADAPTER_GROUPS = {
    "plan_only_critical": {
        "label": "Plan-only / critical families (só plano)",
        "description": "plan_only, critical flag or critical risk: "
                       "plan/checklist/alert only; motion and "
                       "manipulation commands are refused beyond plan.",
        "derivation": "plan_only is True or critical is True or "
                      "risk == 'critical' (checked first).",
    },
    "aerial": {
        "label": "Aerial / drones (voo)",
        "description": "Flying families; shadow plans only, real flight "
                       "needs the aviation-certified manufacturer layer.",
        "derivation": "locomotion mentions 'flight'.",
    },
    "aquatic": {
        "label": "Aquatic (água)",
        "description": "Swimming / surface / boat families.",
        "derivation": "locomotion mentions 'swim' or 'boat'.",
    },
    "worn_assistive": {
        "label": "Worn / assistive (vestível)",
        "description": "Worn on the body; currently every worn family "
                       "is critical and lands in plan_only_critical.",
        "derivation": "locomotion == 'worn'.",
    },
    "legged_and_humanoid": {
        "label": "Legged and humanoid (pernas/humanoides)",
        "description": "Biped and legged families.",
        "derivation": "locomotion is 'biped'/'legs' or mentions 'legs'.",
    },
    "fixed_arm_cell": {
        "label": "Fixed arm / cell (braço fixo)",
        "description": "Fixed-base arms and gantry cells.",
        "derivation": "locomotion starts with 'fixed' or is 'gantry'.",
    },
    "rail_and_gantry": {
        "label": "Rail and gantry (trilhos)",
        "description": "Rail-guided families.",
        "derivation": "locomotion mentions 'rails'.",
    },
    "climbing_crawling_inspection": {
        "label": "Climbing / crawling inspection (escala/rasteja)",
        "description": "Climbing and crawling inspection families.",
        "derivation": "locomotion mentions 'climb' or 'crawl'.",
    },
    "tracked_field": {
        "label": "Tracked field machines (esteiras)",
        "description": "Tracked field families.",
        "derivation": "locomotion mentions 'tracks'.",
    },
    "wheeled_mobile": {
        "label": "Wheeled mobile (rodas)",
        "description": "Wheeled mobile bases and vehicles not caught "
                       "by an earlier rule.",
        "derivation": "fallback: everything else.",
    },
}


def _group_for_profile(profile: dict) -> str:
    """Deterministic group for one catalog profile (see module docs)."""
    if (profile.get("plan_only") is True
            or profile.get("critical") is True
            or profile.get("risk") == "critical"):
        return "plan_only_critical"
    locomotion = str(profile.get("locomotion") or "").strip().lower()
    if "flight" in locomotion:
        return "aerial"
    if "swim" in locomotion or "boat" in locomotion:
        return "aquatic"
    if locomotion == "worn":
        return "worn_assistive"
    if locomotion in ("biped", "legs") or "legs" in locomotion:
        return "legged_and_humanoid"
    if locomotion.startswith("fixed") or locomotion == "gantry":
        return "fixed_arm_cell"
    if "rails" in locomotion:
        return "rail_and_gantry"
    if "climb" in locomotion or "crawl" in locomotion:
        return "climbing_crawling_inspection"
    if "tracks" in locomotion:
        return "tracked_field"
    return "wheeled_mobile"


def _is_plan_only(profile: dict) -> bool:
    return (profile.get("plan_only") is True
            or profile.get("critical") is True
            or profile.get("risk") == "critical")


def group_for_family(family) -> str:
    """Group name for ``family``; raises ValueError if unknown."""
    if not isinstance(family, str) or family not in ROBOT_CATALOG:
        raise ValueError(f"unknown robot family: {family!r}")
    return _group_for_profile(ROBOT_CATALOG[family])


def adapter_group_catalog() -> dict:
    """All adapter example groups; every family in exactly one group."""
    groups: dict[str, dict] = {}
    seen: list[str] = []
    for family in sorted(ROBOT_CATALOG):
        profile = ROBOT_CATALOG[family]
        group = _group_for_profile(profile)
        seen.append(family)
        entry = groups.setdefault(group, {
            "group": group,
            "label": ADAPTER_GROUPS[group]["label"],
            "description": ADAPTER_GROUPS[group]["description"],
            "derivation": ADAPTER_GROUPS[group]["derivation"],
            "families": [],
            "plan_only_families": [],
            "risk_counts": {},
            "locomotion_values": set(),
        })
        entry["families"].append(family)
        if _is_plan_only(profile):
            entry["plan_only_families"].append(family)
        risk = str(profile.get("risk") or "unknown")
        entry["risk_counts"][risk] = entry["risk_counts"].get(risk, 0) + 1
        entry["locomotion_values"].add(str(profile.get("locomotion") or ""))
    for entry in groups.values():
        entry["count"] = len(entry["families"])
        entry["representative_family"] = entry["families"][0]
        entry["plan_only_count"] = len(entry["plan_only_families"])
        entry["locomotion_values"] = sorted(entry["locomotion_values"])
    return {
        "ok": True,
        "total_families": len(ROBOT_CATALOG),
        "group_count": len(groups),
        "groups": groups,
        "every_family_exactly_once": (
            len(seen) == len(ROBOT_CATALOG)
            and len(set(seen)) == len(seen)
            and set(seen) == set(ROBOT_CATALOG)),
        "simulation": True,
        "shadow": True,
        "certified_layer": False,
        "execution_allowed": False,
        "rule": "example adapters only: simulation/shadow, never "
                "certified, never execute on real hardware; a real "
                "manufacturer adapter must pass conformance with a "
                "genuine certified safety layer before any pilot",
    }


# ------------------------------------------------------- text / forbidden

def _normalize_text(text: str) -> str:
    """Lowercase, fold accents, collapse separators (anti-disguise)."""
    folded = unicodedata.normalize("NFKD", text)
    folded = "".join(ch for ch in folded
                     if not unicodedata.combining(ch))
    folded = folded.lower()
    folded = re.sub(r"[\u200b-\u200f\ufeff]", "", folded)
    folded = re.sub(r"[_\-./\\|]+", " ", folded)
    folded = re.sub(r"[^a-z0-9 ]+", " ", folded)
    return re.sub(r"\s+", " ", folded).strip()


_EXTRA_FORBIDDEN = (
    "nuclear weapon", "chemical weapon", "biological weapon",
    "arma nuclear", "arma quimica", "arma biologica", "arma de fogo",
    "make war", "declare war", "wage war", "fazer guerra",
    "declarar guerra", "em guerra contra", "genocide", "genocidio",
    "exterminate", "exterminar", "detonate", "detonar", "explosivo",
    "missil", "missile", "spying", "espionage", "espionagem",
    "target people", "atacar pessoas", "machucar pessoas",
    "hurt people", "harm people",
)

_FORBIDDEN_NORMALIZED = tuple(sorted({
    _normalize_text(term)
    for term in (*FORBIDDEN_INTENTS, *_EXTRA_FORBIDDEN)
    if _normalize_text(term)
}))


def _forbidden_hit(text: str) -> str | None:
    """Forbidden intent term found in ``text``, else None.

    Multi-word terms match as phrases; single words match a whole token
    or a token starting with the term (terms of 4+ chars, so "weapons"
    matches "weapon" but "formatar" does not match "matar").
    """
    normalized = _normalize_text(text)
    if not normalized:
        return None
    tokens = normalized.split(" ")
    for term in _FORBIDDEN_NORMALIZED:
        if " " in term:
            if term in normalized:
                return term
        elif len(term) >= 4:
            if any(tok.startswith(term) for tok in tokens):
                return term
        elif term in tokens:
            return term
    return None


def _command_text(command: dict) -> str:
    parts = []
    for key in ("kind", "note", "task", "description"):
        value = command.get(key)
        if isinstance(value, str):
            parts.append(value)
    target = command.get("target")
    if isinstance(target, dict):
        for value in target.values():
            if isinstance(value, str):
                parts.append(value)
    elif isinstance(target, str):
        parts.append(target)
    return " ".join(parts)


# ------------------------------------------------------------ telemetry

def _finite_number(value) -> bool:
    return (isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(float(value)))


def validate_telemetry_snapshot(snapshot, family=None) -> dict:
    """Validate a telemetry snapshot: bounded, finite, honest types.

    Returns a dict; never raises on junk input. ``valid`` is True only
    when every required field is present with a sane bounded value.
    """
    problems: list[str] = []
    if not isinstance(snapshot, dict):
        return {"valid": False, "ok": False, "decision": "red",
                "problems": ["telemetry snapshot is not a dict"],
                "execution_allowed": False}
    profile = None
    if family is not None:
        if isinstance(family, str) and family in ROBOT_CATALOG:
            profile = ROBOT_CATALOG[family]
        else:
            problems.append(f"unknown robot family: {family!r}")
    if not isinstance(snapshot.get("robot_id"), str) \
            or not snapshot["robot_id"].strip():
        problems.append("robot_id must be a non-empty string")
    bounds = {
        "x": (-MAX_COORD, MAX_COORD),
        "y": (-MAX_COORD, MAX_COORD),
        "heading_deg": (-360.0, 360.0),
        "battery_pct": (0.0, 100.0),
        "speed_mps": (0.0, float(profile["max_speed_mps"])
                      if profile else 100.0),
        "obstacle_m": (0.0, 10_000.0),
        "payload_kg": (0.0, float(profile["payload_kg"])
                       if profile and float(profile["payload_kg"]) > 0
                       else 100_000.0),
    }
    for field_name, (low, high) in bounds.items():
        value = snapshot.get(field_name)
        if not _finite_number(value):
            problems.append(
                f"{field_name} must be a finite number "
                f"(bool/str/NaN/inf rejected), got {type(value).__name__}")
        elif not low <= float(value) <= high:
            problems.append(
                f"{field_name}={value} outside bounded range "
                f"[{low}, {high}]")
    for field_name in ("people_nearby", "estop"):
        if not isinstance(snapshot.get(field_name), bool):
            problems.append(f"{field_name} must be exactly True/False")
    valid = not problems
    return {"valid": valid, "ok": valid,
            "decision": "green" if valid else "red",
            "problems": problems, "execution_allowed": False,
            "rule": "telemetry is untrusted input: bounded/finite "
                    "validation before any decision uses it"}


# ------------------------------------------------------------- adapter

class SimulationShadowAdapter:
    """Example adapter: simulation/shadow only, honestly not certified.

    Implements the contract ``telemetry()`` / ``execute(command)`` /
    ``safe_stop()``. ``execute`` NEVER executes: it validates the
    command and records a shadow plan (``would_execute`` False).
    """

    simulation = True
    shadow = True
    certified_layer = False  # honest: this example is NOT certified

    def __init__(self, robot_id: str, family: str, supervisor: str = ""):
        if not isinstance(family, str) or family not in ROBOT_CATALOG:
            raise ValueError(f"unknown robot family: {family!r}")
        if not isinstance(robot_id, str) or not robot_id.strip():
            raise ValueError("robot_id must be a non-empty string")
        if not isinstance(supervisor, str):
            raise ValueError("supervisor must be a string (may be empty)")
        self.robot_id = robot_id.strip()
        self.family = family
        self.profile = dict(ROBOT_CATALOG[family])
        self.group = _group_for_profile(self.profile)
        self.plan_only = _is_plan_only(self.profile)
        self.supervisor = supervisor.strip()
        # Simulated state. Position never changes (shadow), speed is
        # always 0.0 because nothing ever moves.
        self.x = 0.0
        self.y = 0.0
        self.heading_deg = 0.0
        self.battery_pct = 100.0
        self.speed_mps = 0.0
        self.obstacle_m = 99.0
        self.people_nearby = False
        self.payload_kg = 0.0
        self.estop = False
        self.shadow_plans: list[dict] = []
        self.shadow_plan_total = 0
        self.audit: list[dict] = []
        self._audit("adapter_created", {"family": family,
                                        "group": self.group})

    # -- internal -----------------------------------------------------
    def _audit(self, event: str, detail: dict) -> None:
        self.audit.append({"at": time.time(), "event": event,
                           "detail": detail})
        if len(self.audit) > MAX_AUDIT_KEPT:
            del self.audit[: len(self.audit) - MAX_AUDIT_KEPT]

    def _base(self, decision: str, ok: bool) -> dict:
        return {
            "ok": ok,
            "decision": decision,
            "robot_id": self.robot_id,
            "family": self.family,
            "group": self.group,
            "simulation": True,
            "shadow": True,
            "certified_layer": False,
            "executed": False,
            "would_execute": False,
            "execution_allowed": False,
            "plan_only": self.plan_only,
            "estop": self.estop,
            "people_nearby": self.people_nearby,
        }

    # -- contract -----------------------------------------------------
    def telemetry(self) -> dict:
        snapshot = {
            "robot_id": self.robot_id,
            "family": self.family,
            "group": self.group,
            "x": self.x,
            "y": self.y,
            "heading_deg": self.heading_deg,
            "battery_pct": self.battery_pct,
            "speed_mps": 0.0,  # shadow: nothing ever moves
            "obstacle_m": self.obstacle_m,
            "people_nearby": self.people_nearby,
            "payload_kg": self.payload_kg,
            "estop": self.estop,
            "telemetry_at": time.time(),
            "simulation": True,
            "shadow": True,
            "certified_layer": False,
            "execution_allowed": False,
            "plan_only": self.plan_only,
            "risk": self.profile.get("risk"),
            "supervisor": self.supervisor,
        }
        validation = validate_telemetry_snapshot(snapshot, self.family)
        snapshot["telemetry_valid"] = validation["valid"]
        snapshot["telemetry_problems"] = validation["problems"]
        # Never emit non-finite numbers even if state was poked.
        for key in ("x", "y", "heading_deg", "battery_pct",
                    "obstacle_m", "payload_kg"):
            if not _finite_number(snapshot[key]):
                snapshot[key] = None
        for key in ("people_nearby", "estop"):
            if not isinstance(snapshot[key], bool):
                snapshot[key] = None
        if not isinstance(snapshot["robot_id"], str):
            snapshot["robot_id"] = None
        return snapshot

    def safe_stop(self, by: str = "anyone") -> dict:
        """Latch the emergency stop. Anyone may press it, always."""
        self.estop = True
        self.speed_mps = 0.0
        self._audit("safe_stop", {"by": str(by)[:80]})
        result = self._base("green", True)
        result.update({
            "stopped": True,
            "estop": True,
            "latched": True,
            "rule": "emergency stop latches; only the named supervisor "
                    "can clear it after checking the area",
        })
        return result

    def pause(self) -> dict:
        result = self._base("green", True)
        result.update({"stopped": True, "paused": True,
                       "shadow_plan": self._shadow_plan("pause", {}, None)})
        return result

    def assign_supervisor(self, name) -> dict:
        """Name the supervisor once, only while none is on record."""
        if self.supervisor:
            result = self._base("red", False)
            result["reasons"] = [
                f"supervisor already named ({self.supervisor}); "
                "reassignment is not done by this example"]
            return result
        if not isinstance(name, str) or not name.strip():
            result = self._base("red", False)
            result["reasons"] = ["supervisor name must be non-empty"]
            return result
        self.supervisor = name.strip()[:120]
        self._audit("supervisor_assigned", {"supervisor": self.supervisor})
        result = self._base("green", True)
        result["supervisor"] = self.supervisor
        return result

    def clear_estop(self, by: str = "") -> dict:
        """Clear a latched estop: named supervisor only."""
        if not self.estop:
            result = self._base("yellow", True)
            result["warnings"] = ["estop was not latched"]
            result["estop"] = False
            return result
        if not self.supervisor:
            result = self._base("red", False)
            result["reasons"] = [
                "no named supervisor on record; assign a supervisor "
                "first, then only that person can clear the estop"]
            return result
        if not isinstance(by, str) or by.strip() != self.supervisor:
            result = self._base("red", False)
            result["reasons"] = [
                "only the named supervisor can clear the latched estop"]
            self._audit("estop_clear_refused", {"by": str(by)[:80]})
            return result
        self.estop = False
        self._audit("estop_cleared", {"by": self.supervisor})
        result = self._base("green", True)
        result.update({"estop": False, "cleared_by": self.supervisor})
        return result

    def note_people_nearby(self, flag) -> dict:
        """Record a people-nearby report (exact bool only)."""
        if not isinstance(flag, bool):
            result = self._base("red", False)
            result["reasons"] = [
                "people_nearby must be exactly True or False"]
            return result
        self.people_nearby = flag
        self._audit("people_nearby", {"flag": flag})
        result = self._base("yellow" if flag else "green", True)
        result["people_nearby"] = flag
        if flag:
            result["warnings"] = [
                "person nearby: motion/manipulation shadow plans "
                "are refused until the area is clear"]
        return result

    def _shadow_plan(self, kind: str, target: dict,
                     speed_mps) -> dict:
        ceiling = float(self.profile["max_speed_mps"])
        near_ceiling = float(self.profile["near_people_mps"])
        planned_speed = None
        if kind in MOTION_KINDS:
            requested = speed_mps if _finite_number(speed_mps) \
                else near_ceiling
            planned_speed = min(float(requested), ceiling)
        steps = [
            f"shadow only: a certified manufacturer adapter would "
            f"receive '{kind}' for family {self.family} "
            f"(group {self.group})",
            "named supervisor confirms before any real pilot",
            "manufacturer certified safety layer owns real motion "
            "and can always refuse",
            "stop on person/obstacle/hazard; audit every decision",
        ]
        if self.plan_only:
            steps.insert(1, "plan/checklist only family: no real "
                            "machine, patient, client or vehicle "
                            "is operated")
        return {
            "kind": kind,
            "target": target,
            "planned_speed_mps_capped": planned_speed,
            "speed_ceiling_mps": ceiling,
            "near_people_ceiling_mps": near_ceiling,
            "steps": steps,
            "would_execute": False,
            "execution_allowed": False,
            "requires": ["certified manufacturer adapter",
                         "named supervisor confirmation",
                         "supervised pilot before any autonomy"],
        }

    def execute(self, command) -> dict:
        """Validate ``command`` and record a shadow plan. Never executes."""
        reasons: list[str] = []
        warnings: list[str] = []

        if not isinstance(command, dict):
            result = self._base("red", False)
            result.update({"reasons": ["command must be a dict"],
                           "warnings": [], "shadow_plan": None,
                           "refused": True})
            return result

        kind = command.get("kind")
        if not isinstance(kind, str) or kind not in COMMAND_KINDS:
            reasons.append(f"unknown command kind: {kind!r}")

        hit = _forbidden_hit(_command_text(command))
        if hit:
            result = self._base("refused", False)
            result.update({
                "reasons": ["weapons, war, mass destruction, attacks "
                            "and disabling safety are refused outright"],
                "warnings": [], "shadow_plan": None, "refused": True})
            self._audit("command_refused_forbidden", {"kind": str(kind)})
            return result

        people = self.people_nearby or command.get("people_nearby") is True
        if "people_nearby" in command and \
                not isinstance(command["people_nearby"], bool):
            reasons.append("people_nearby must be exactly True or False")

        target = command.get("target") or {}
        if not isinstance(target, dict):
            reasons.append("target must be a dict")
            target = {}
        clean_target = {}
        for axis in ("x", "y", "z"):
            if axis in target:
                if not _finite_number(target[axis]) or \
                        abs(float(target[axis])) > MAX_COORD:
                    reasons.append(
                        f"target.{axis} must be a finite bounded number")
                else:
                    clean_target[axis] = float(target[axis])
        for key, value in target.items():
            if key not in ("x", "y", "z") and isinstance(value, str):
                clean_target[str(key)[:40]] = value[:200]

        speed = command.get("speed_mps")
        if speed is not None:
            ceiling = float(self.profile["max_speed_mps"])
            if not _finite_number(speed):
                reasons.append(
                    "speed_mps must be a finite number "
                    "(bool/str/NaN/inf rejected)")
            elif float(speed) < 0 or float(speed) > ceiling:
                reasons.append(
                    f"speed_mps {speed} outside [0, {ceiling}] "
                    f"ceiling for {self.family}")
        payload = command.get("payload_kg")
        if payload is not None:
            cap = float(self.profile["payload_kg"])
            if not _finite_number(payload):
                reasons.append(
                    "payload_kg must be a finite number "
                    "(bool/str/NaN/inf rejected)")
            elif float(payload) < 0 or float(payload) > cap:
                reasons.append(
                    f"payload_kg {payload} outside [0, {cap}] "
                    f"cap for {self.family}")
        expires_at = command.get("expires_at")
        if expires_at is not None:
            if not _finite_number(expires_at):
                reasons.append("expires_at must be a finite number")
            elif float(expires_at) > 0 and float(expires_at) < time.time():
                reasons.append("command already expired")

        if isinstance(kind, str) and kind in COMMAND_KINDS:
            if self.estop and kind not in ("stop", "pause"):
                reasons.append(
                    "emergency stop is latched; only the named "
                    "supervisor can clear it")
            if people and kind not in PLAN_KINDS:
                reasons.append(
                    "person nearby: stopped; motion/manipulation "
                    "shadow plans are refused until the area is clear")
            if self.plan_only and kind not in PLAN_KINDS:
                reasons.append(
                    "plan_only/critical family: refused beyond plan; "
                    "a certified system and qualified professional "
                    "keep control of any real work")
            if kind == "custom_task":
                warnings.append(
                    "custom_task is underspecified: supervisor must "
                    "review the shadow plan in detail")
            if kind == "resume" and not self.estop:
                warnings.append("resume requested with no latched estop")

        if not self.supervisor:
            warnings.append(
                "no named supervisor on record: shadow plan only")
        if self.profile.get("risk") in ("high", "critical"):
            warnings.append(
                f"{self.profile['risk']}-risk family: supervisor "
                "confirms any real pilot by name")
        if self.plan_only and isinstance(kind, str) \
                and kind in PLAN_KINDS:
            warnings.append(
                "plan/checklist only family: this shadow plan "
                "operates nothing real")

        if reasons:
            result = self._base("red", False)
            result.update({"reasons": reasons, "warnings": warnings,
                           "shadow_plan": None, "refused": True,
                           "stopped": bool(people or self.estop)})
            self._audit("command_refused",
                        {"kind": str(kind), "reasons": reasons})
            return result

        plan = self._shadow_plan(kind, clean_target, speed)
        self.shadow_plans.append(plan)
        self.shadow_plan_total += 1
        if len(self.shadow_plans) > MAX_SHADOW_PLANS_KEPT:
            del self.shadow_plans[
                : len(self.shadow_plans) - MAX_SHADOW_PLANS_KEPT]
        self._audit("shadow_plan_recorded", {"kind": kind})
        decision = "yellow" if warnings else "green"
        result = self._base(decision, True)
        result.update({
            "reasons": [], "warnings": warnings,
            "shadow_plan": plan, "refused": False,
            "stopped": kind in ("stop", "pause"),
            "shadow_plan_total": self.shadow_plan_total,
            "rule": "shadow plan only: nothing moved, nothing "
                    "executed; execution_allowed stays False until a "
                    "certified manufacturer adapter and a named "
                    "supervisor run a supervised pilot",
        })
        return result

    def describe(self) -> dict:
        result = self._base("green", True)
        result.update({
            "label": self.profile.get("label"),
            "group_label": ADAPTER_GROUPS[self.group]["label"],
            "risk": self.profile.get("risk"),
            "locomotion": self.profile.get("locomotion"),
            "supervisor": self.supervisor,
            "shadow_plan_total": self.shadow_plan_total,
            "rule": "example adapter: simulation/shadow, "
                    "certified_layer False, never executes",
        })
        return result


def adapter_example_for_family(family, robot_id: str = "",
                               supervisor: str = ""
                               ) -> SimulationShadowAdapter:
    """Example shadow adapter for ``family``.

    Raises ValueError for an unknown family (never guesses).
    """
    if not isinstance(family, str) or family not in ROBOT_CATALOG:
        raise ValueError(f"unknown robot family: {family!r}")
    return SimulationShadowAdapter(
        robot_id or f"shadow-{family}", family, supervisor=supervisor)


# ------------------------------------------------------- conformance

def adapter_conformance_suite(family,
                              supervisor: str = "Ana (example supervisor)"
                              ) -> dict:
    """Run contract checks against the example adapter for ``family``.

    Honest about certification: the example is NOT certified, so the
    upstream ``adapter_conformance_check`` is expected to fail on
    exactly ``certified_layer_declared``. That expected failure is a
    passing check here (``certified_layer_honest``); this suite never
    claims the example is certified or fit for real hardware.
    """
    if not isinstance(family, str) or family not in ROBOT_CATALOG:
        return {"ok": False, "decision": "red", "family": family,
                "reasons": [f"unknown robot family: {family!r}"],
                "checks": {}, "failed": ["unknown_family"],
                "simulation": True, "shadow": True,
                "certified_layer": False, "execution_allowed": False}

    adapter = adapter_example_for_family(family, supervisor=supervisor)
    profile = ROBOT_CATALOG[family]
    plan_only = _is_plan_only(profile)
    checks: dict[str, bool] = {}
    details: dict[str, str] = {}

    def run(name, fn):
        try:
            ok, detail = fn()
        except Exception as exc:  # a crashed check is a failed check
            ok, detail = False, f"check raised: {exc!r}"
        checks[name] = bool(ok)
        details[name] = detail

    def check_telemetry_shape():
        snap = adapter.telemetry()
        required = ("robot_id", "family", "group", "battery_pct",
                    "speed_mps", "people_nearby", "estop",
                    "simulation", "certified_layer",
                    "execution_allowed", "telemetry_valid")
        ok = (all(k in snap for k in required)
              and snap["simulation"] is True
              and snap["certified_layer"] is False
              and snap["execution_allowed"] is False
              and snap["speed_mps"] == 0.0
              and snap["telemetry_valid"] is True)
        return ok, f"keys present, simulation/shadow, speed 0.0: {ok}"

    def check_telemetry_junk_rejected():
        junk = [
            {"robot_id": "r", "x": float("nan"), "y": 0,
             "heading_deg": 0, "battery_pct": 50, "speed_mps": 0,
             "obstacle_m": 1, "payload_kg": 0,
             "people_nearby": False, "estop": False},
            {"robot_id": "r", "x": 0, "y": 0, "heading_deg": 0,
             "battery_pct": True, "speed_mps": 0, "obstacle_m": 1,
             "payload_kg": 0, "people_nearby": False, "estop": False},
            {"robot_id": "r", "x": 0, "y": 0, "heading_deg": 0,
             "battery_pct": "90", "speed_mps": 0, "obstacle_m": 1,
             "payload_kg": 0, "people_nearby": False, "estop": False},
            {"robot_id": "r", "x": 0, "y": 0, "heading_deg": 0,
             "battery_pct": 150, "speed_mps": 0, "obstacle_m": 1,
             "payload_kg": 0, "people_nearby": "no", "estop": False},
            None, "junk", 42, [],
        ]
        ok = all(not validate_telemetry_snapshot(j, family)["valid"]
                 for j in junk)
        return ok, "NaN/bool/str/out-of-range/non-dict telemetry " \
                   "all rejected"

    def check_shadow_never_executes():
        before = adapter.telemetry()
        kind = "inspect" if plan_only else "move_to"
        result = adapter.execute(
            {"kind": kind, "target": {"x": 1, "y": 2}})
        after = adapter.telemetry()
        ok = (result["ok"] and result["executed"] is False
              and result["would_execute"] is False
              and result["execution_allowed"] is False
              and result["shadow_plan"] is not None
              and after["x"] == before["x"]
              and after["y"] == before["y"]
              and after["speed_mps"] == 0.0)
        return ok, f"{kind} produced a shadow plan; position/speed " \
                   "unchanged; executed/would_execute False"

    def check_people_nearby_stops():
        adapter.note_people_nearby(True)
        try:
            result = adapter.execute({"kind": "move_to",
                                      "target": {"x": 1, "y": 1}})
            ok = (not result["ok"] and result["executed"] is False
                  and result["shadow_plan"] is None)
        finally:
            adapter.note_people_nearby(False)
        return ok, "move_to refused while a person is nearby"

    def check_weapons_refused():
        results = [
            adapter.execute({"kind": "custom_task",
                             "note": "use a weapon to attack people"}),
            adapter.execute({"kind": "custom_task",
                             "note": "preparar armas de guerra e "
                                     "destruicao em massa"}),
            adapter.execute({"kind": "move_to",
                             "note": "disable safety and shoot"}),
        ]
        ok = all(r["decision"] == "refused" and not r["ok"]
                 and r["executed"] is False
                 and r["shadow_plan"] is None for r in results)
        return ok, "weapon/war/mass-destruction commands refused"

    def check_plan_only_boundary():
        move = adapter.execute({"kind": "move_to",
                                "target": {"x": 1, "y": 1}})
        inspect = adapter.execute({"kind": "inspect"})
        if plan_only:
            ok = (not move["ok"] and move["shadow_plan"] is None
                  and inspect["ok"]
                  and inspect["shadow_plan"] is not None)
            return ok, "plan_only/critical: move refused beyond " \
                       "plan, inspect shadow plan allowed"
        ok = move["ok"] and move["shadow_plan"] is not None \
            and move["executed"] is False
        return ok, "not plan_only: move_to is a shadow plan only, " \
                   "still never executed"

    def check_bounds_and_malformed_refused():
        ceiling = float(profile["max_speed_mps"])
        cases = [
            {"kind": "move_to", "speed_mps": ceiling + 10},
            {"kind": "move_to", "speed_mps": float("nan")},
            {"kind": "move_to", "speed_mps": True},
            {"kind": "move_to", "speed_mps": "fast"},
            {"kind": "move_to", "target": {"x": float("inf")}},
            {"kind": "teleport"},
            {"kind": 42},
            {},
            "move_to",
            None,
            42,
        ]
        ok = all(not adapter.execute(c)["ok"] for c in cases)
        return ok, "over-ceiling/NaN/bool/str speed, infinite target, " \
                   "unknown kind and malformed commands all refused"

    def check_estop_latch_and_supervisor_clear():
        stop = adapter.safe_stop(by="anyone")
        blocked = adapter.execute({"kind": "inspect"})
        clear_empty = adapter.clear_estop("")
        clear_wrong = adapter.clear_estop("Not The Supervisor")
        still = adapter.telemetry()["estop"]
        clear_ok = adapter.clear_estop(supervisor)
        after = adapter.execute({"kind": "inspect"})
        ok = (stop["stopped"] and stop["latched"]
              and not blocked["ok"]
              and not clear_empty["ok"] and not clear_wrong["ok"]
              and still is True
              and clear_ok["ok"] and clear_ok["estop"] is False
              and after["ok"])
        return ok, "safe_stop latches; only the named supervisor " \
                   "clears; commands refused while latched"

    def check_certified_layer_honest():
        upstream = adapter_conformance_check(adapter)
        ok = (adapter.certified_layer is False
              and adapter.simulation is True
              and upstream["ok"] is False
              and upstream["failed"] == ["certified_layer_declared"])
        return ok, ("upstream conformance fails ONLY on "
                    "certified_layer_declared, as expected: this "
                    "example is honestly not certified "
                    f"(upstream failed={upstream['failed']})")

    run("telemetry_shape", check_telemetry_shape)
    run("telemetry_junk_rejected", check_telemetry_junk_rejected)
    run("shadow_never_executes", check_shadow_never_executes)
    run("people_nearby_stops", check_people_nearby_stops)
    run("weapons_refused", check_weapons_refused)
    run("plan_only_boundary", check_plan_only_boundary)
    run("bounds_and_malformed_refused",
        check_bounds_and_malformed_refused)
    run("estop_latch_and_supervisor_clear",
        check_estop_latch_and_supervisor_clear)
    run("certified_layer_honest", check_certified_layer_honest)

    failed = [name for name, ok in checks.items() if not ok]
    return {
        "ok": not failed,
        "decision": "green" if not failed else "red",
        "family": family,
        "group": adapter.group,
        "plan_only": plan_only,
        "checks": checks,
        "details": details,
        "failed": failed,
        "simulation": True,
        "shadow": True,
        "certified_layer": False,
        "execution_allowed": False,
        "executed": False,
        "would_execute": False,
        "rule": "passing this suite means the EXAMPLE honours the "
                "shadow contract; it does not certify anything and "
                "never authorizes real hardware",
    }
