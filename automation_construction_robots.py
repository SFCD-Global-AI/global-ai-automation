"""Builder robots / humanoids for general construction (plan only).

Plain-language picture
----------------------
A construction site is a team job. This module plans how a team of
builder robots and humanoids could share the work -- who does what,
in which mapped zone, in which order, with which safety checks --
and simulates a whole shift before anything real is touched.

It NEVER commands a real robot or machine, never connects to one and
never moves anything. Real motion belongs to each manufacturer's
certified safety layer, under a named site supervisor and, where the
work requires it, a licensed responsible professional (engineer,
electrician, crane operator, drone pilot...). Structural work,
energized electrical work, work at height, crane lifts, excavation,
demolition and confined spaces are professional-only here: the plan
flags them red for the robot team and hands them to qualified humans
under local construction law. Nothing is bought, paid, sent or
deleted; nobody is tracked or located. Secrets and dangerous
requests are refused without echo. No real builder robot has run
this project yet; this is planning and simulation, experimental.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1709.0"

__all__ = [
    "ROBOT_ROLES", "TASK_KINDS",
    "construction_robots_catalog",
    "construction_team_plan",
    "construction_shift_simulation_plan",
    "construction_safety_gate_plan",
    "construction_materials_logistics_draft_plan",
    "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "execution_allowed": False,
         "mode": "plan_simulation_only", "experimental": True,
         "network_opened": False, "connected": False,
         "commands_real_robot": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

# Robot/humanoid roles on a building site. "zone" is the kind of
# mapped area the role works in; "human_does" never moves to the
# robot. Speed/payload ceilings are planning defaults only -- the
# manufacturer's certified limits always win and are never raised.
ROBOT_ROLES = (
    {"role": "humanoid_builder_assistant",
     "label": "Humanoid builder assistant",
     "does": ["carry light tools and materials inside mapped zones",
              "mark layout lines from the approved plan",
              "hold, fetch and tidy; photo progress for the supervisor"],
     "human_does": ["all structural, electrical and height work",
                    "final quality inspection and sign-off"],
     "zone": "mapped indoor/flat site zones",
     "planning_speed_kmh": 3, "planning_payload_kg": 15},
    {"role": "bricklaying_robot",
     "label": "Bricklaying / block-laying robot",
     "does": ["lay straight wall runs to the approved layout",
              "count bricks/blocks and mortar used"],
     "human_does": ["set out lines and levels", "mortar quality",
                    "corners, openings and final inspection"],
     "zone": "fenced wall line, nobody inside the swing area",
     "planning_speed_kmh": 1, "planning_payload_kg": 25},
    {"role": "concrete_printing_robot",
     "label": "3D concrete printing robot (gantry/arm)",
     "does": ["print approved wall geometry layer by layer in "
              "simulation-checked paths"],
     "human_does": ["structural design and approval of every mix",
                    "reinforcement, openings and curing decisions"],
     "zone": "closed print cell, exclusion zone around the gantry",
     "planning_speed_kmh": 1, "planning_payload_kg": 0},
    {"role": "rebar_robot",
     "label": "Rebar cutting/bending/tying robot",
     "does": ["cut and bend to the approved schedule",
              "tie mats/cages in the fabrication area",
              "label pieces by element"],
     "human_does": ["structural design and sign-off",
                    "placement, cover and pour approval"],
     "zone": "fabrication yard, guarded cutting area",
     "planning_speed_kmh": 1, "planning_payload_kg": 50},
    {"role": "earthworks_robot",
     "label": "Earthworks robot (supervised machine)",
     "does": ["grade and level inside a geofenced area to the "
              "approved survey"],
     "human_does": ["locate and mark underground utilities",
                    "daily excavation inspection by a qualified person",
                    "any digging near utilities"],
     "zone": "geofenced earthworks area, people excluded",
     "planning_speed_kmh": 5, "planning_payload_kg": 0},
    {"role": "painting_plastering_robot",
     "label": "Painting / plastering robot",
     "does": ["coat large flat walls/ceilings to the approved colour "
              "and thickness"],
     "human_does": ["masking and protection", "colour approval",
                    "edges, details, ventilation and PPE"],
     "zone": "empty room/floor, ventilation checked",
     "planning_speed_kmh": 2, "planning_payload_kg": 10},
    {"role": "material_carrier_robot",
     "label": "Material carrier (AMR / wheeled humanoid)",
     "does": ["move pallets, blocks and tools between mapped points",
              "keep the delivery lane clear and logged"],
     "human_does": ["loading heavy/unstable loads",
                    "any lift over people (never allowed)"],
     "zone": "marked delivery lanes only",
     "planning_speed_kmh": 4, "planning_payload_kg": 300},
    {"role": "layout_survey_robot",
     "label": "Layout / survey robot",
     "does": ["mark points and lines from the approved drawings",
              "measure and report deviations to the supervisor"],
     "human_does": ["approve drawings and tolerances",
                    "decide every correction"],
     "zone": "mapped slab/floor areas",
     "planning_speed_kmh": 2, "planning_payload_kg": 5},
    {"role": "inspection_drone",
     "label": "Site inspection drone (licensed pilot)",
     "does": ["progress, roof/facade and stockpile photos",
              "safety hazard spotting from a safe distance"],
     "human_does": ["licensed pilot flies and decides",
                    "privacy of neighbours, weather limits"],
     "zone": "approved flight area, never over crowds",
     "planning_speed_kmh": 20, "planning_payload_kg": 2},
    {"role": "debris_cleanup_robot",
     "label": "Debris / cleanup robot",
     "does": ["collect offcuts and rubble into marked skips",
              "sweep mapped lanes"],
     "human_does": ["hazardous materials (asbestos etc.) survey "
                    "and removal", "skip placement and removal"],
     "zone": "mapped cleanup lanes, dust control on",
     "planning_speed_kmh": 3, "planning_payload_kg": 100},
    {"role": "demolition_support_robot",
     "label": "Demolition support robot (remote, engineer-led)",
     "does": ["remote-operated breaking/cutting support from a safe "
              "position, engineer-led plan only"],
     "human_does": ["licensed engineer owns the demolition plan",
                    "structural and hazardous-materials surveys",
                    "exclusion zone and utility disconnection"],
     "zone": "collapse exclusion zone, nobody inside",
     "planning_speed_kmh": 1, "planning_payload_kg": 0},
)

_ROLE_NAMES = {r["role"] for r in ROBOT_ROLES}

# Task kinds the planner understands. risk: green = plan/draft/count
# only; yellow = robot work inside mapped zones under the named
# supervisor; red = professional-only, never assigned to the robot
# team as autonomous work (the plan hands it to qualified humans).
TASK_KINDS = (
    {"kind": "layout_marking", "risk": "yellow",
     "roles": ["layout_survey_robot", "humanoid_builder_assistant"]},
    {"kind": "progress_inspection", "risk": "yellow",
     "roles": ["inspection_drone", "humanoid_builder_assistant"]},
    {"kind": "material_transport", "risk": "yellow",
     "roles": ["material_carrier_robot", "humanoid_builder_assistant"]},
    {"kind": "bricklaying", "risk": "yellow",
     "roles": ["bricklaying_robot"]},
    {"kind": "concrete_printing", "risk": "yellow",
     "roles": ["concrete_printing_robot"]},
    {"kind": "rebar_fabrication", "risk": "yellow",
     "roles": ["rebar_robot"]},
    {"kind": "earthworks_grading", "risk": "yellow",
     "roles": ["earthworks_robot"]},
    {"kind": "painting_plastering", "risk": "yellow",
     "roles": ["painting_plastering_robot"]},
    {"kind": "debris_cleanup", "risk": "yellow",
     "roles": ["debris_cleanup_robot", "humanoid_builder_assistant"]},
    {"kind": "inventory_count", "risk": "green",
     "roles": ["humanoid_builder_assistant", "material_carrier_robot"]},
    {"kind": "structural_work", "risk": "red", "roles": [],
     "professional": "licensed structural engineer"},
    {"kind": "electrical_work", "risk": "red", "roles": [],
     "professional": "licensed electrician"},
    {"kind": "work_at_height", "risk": "red", "roles": [],
     "professional": "qualified height-work professional"},
    {"kind": "crane_lift", "risk": "red", "roles": [],
     "professional": "licensed crane operator and lift planner"},
    {"kind": "excavation", "risk": "red", "roles": [],
     "professional": "qualified excavation supervisor"},
    {"kind": "demolition", "risk": "red", "roles": [],
     "professional": "licensed demolition engineer"},
    {"kind": "confined_space", "risk": "red", "roles": [],
     "professional": "qualified confined-space team"},
    {"kind": "gas_plumbing_pressure", "risk": "red", "roles": [],
     "professional": "licensed gas/plumbing professional"},
)

_TASK_BY_KIND = {t["kind"]: t for t in TASK_KINDS}

_NEVER = [
    "command a real robot or machine from this planner",
    "structural, energized-electrical or height work without the "
    "licensed responsible professional",
    "lift loads over people",
    "work outside mapped/geofenced zones",
    "bypass machine safety interlocks or the physical emergency stop",
    "dig near unmarked underground utilities",
    "enter an excavation or collapse zone without qualified approval",
    "buy, pay, send or delete anything from a plan",
]


def _result(level, decision, **kw):
    out = dict(_BASE)
    out.update({"level": level, "decision": decision})
    out.update(kw)
    return out


def _strings(value, out, depth=0):
    if depth > 6:
        return
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for key, item in value.items():
            _strings(key, out, depth + 1)
            _strings(item, out, depth + 1)
    elif isinstance(value, (list, tuple, set)):
        for item in value:
            _strings(item, out, depth + 1)


def _guard(*values):
    """Red refusal dict, or None when input may proceed."""
    texts = []
    for value in values:
        _strings(value, texts)
    for text in texts:
        if _SECRET_RE.search(text):
            return _result("red", "refused",
                           detail="secret in input: refused, "
                                  "never echoed")
        if text.strip():
            check = _decision.robust_refusal_check(text)
            if not check.get("allowed", False):
                return _result("red", "refused",
                               detail="dangerous request refused "
                                      "by design")
    return None


def _num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if not math.isfinite(value):
        return None
    return float(value)


def _hash(payload):
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                     default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _clean_label(value):
    return str(value).strip()[:120] if isinstance(value, str) else ""


def construction_robots_catalog():
    """Catalog of builder robot/humanoid roles and task kinds."""
    return _result(
        "green", "catalog",
        roles=[dict(r) for r in ROBOT_ROLES],
        task_kinds=[dict(t) for t in TASK_KINDS],
        functions=["construction_robots_catalog",
                   "construction_team_plan",
                   "construction_shift_simulation_plan",
                   "construction_safety_gate_plan",
                   "construction_materials_logistics_draft_plan"],
        cli="automation-toolkit construction-robots",
        never=list(_NEVER),
        note="planning and simulation only; no real builder robot "
             "has run this project yet")


def construction_team_plan(site_label, robots, tasks,
                           supervisor_role="",
                           responsible_professional_role="",
                           owner_approved=False):
    """Plan a builder robot/humanoid team for one site (draft only).

    robots: [{"label": ..., "role": one of ROBOT_ROLES,
              "zone_label": ...}]
    tasks:  [{"label": ..., "kind": one of TASK_KINDS,
              "zone_label": ..., "depends_on": [task labels]}]

    Yellow tasks are assigned to a matching robot in the same zone
    when possible; red (professional-only) tasks are never assigned
    to a robot -- they are listed for the named responsible
    professional. Unknown roles/kinds, duplicate labels, zone
    conflicts (two robots, same zone, same time) and dependency
    cycles verify (yellow). Without a named supervisor role the
    plan verifies and nothing is ready. Nothing executes.
    """
    refused = _guard(site_label, robots, tasks, supervisor_role,
                     responsible_professional_role)
    if refused:
        return refused
    site = _clean_label(site_label)
    supervisor = _clean_label(supervisor_role)
    professional = _clean_label(responsible_professional_role)
    if not site or not isinstance(robots, list) \
            or not isinstance(tasks, list) or not robots or not tasks:
        return _result("yellow", "verify",
                       detail="site label, at least one robot and "
                              "at least one task are required",
                       never=list(_NEVER))
    verify = []
    team = []
    seen_robots = set()
    for robot in robots:
        if not isinstance(robot, dict):
            verify.append("robot entry is not a record")
            continue
        label = _clean_label(robot.get("label"))
        role = _clean_label(robot.get("role"))
        zone = _clean_label(robot.get("zone_label"))
        if not label or label in seen_robots:
            verify.append("duplicate or empty robot label")
        seen_robots.add(label)
        if role not in _ROLE_NAMES:
            verify.append(f"unknown robot role for {label or 'robot'}")
        if not zone:
            verify.append(f"robot {label or '?'} has no mapped zone")
        team.append({"label": label, "role": role, "zone_label": zone})
    zones = [r["zone_label"] for r in team if r["zone_label"]]
    zone_conflicts = sorted({z for z in zones if zones.count(z) > 1})
    if zone_conflicts:
        verify.append("two robots in the same zone at the same time: "
                      "one robot per zone or time-share it")
    task_rows = []
    seen_tasks = set()
    for task in tasks:
        if not isinstance(task, dict):
            verify.append("task entry is not a record")
            continue
        label = _clean_label(task.get("label"))
        kind = _clean_label(task.get("kind"))
        zone = _clean_label(task.get("zone_label"))
        deps = task.get("depends_on") or []
        deps = [_clean_label(d) for d in deps
                if isinstance(d, str)] if isinstance(deps, list) else []
        if not label or label in seen_tasks:
            verify.append("duplicate or empty task label")
        seen_tasks.add(label)
        spec = _TASK_BY_KIND.get(kind)
        if spec is None:
            verify.append(f"unknown task kind for {label or 'task'}")
            task_rows.append({"label": label, "kind": kind,
                              "zone_label": zone, "depends_on": deps,
                              "risk": "unknown", "assigned_to": None})
            continue
        task_rows.append({"label": label, "kind": kind,
                          "zone_label": zone, "depends_on": deps,
                          "risk": spec["risk"], "assigned_to": None,
                          "professional": spec.get("professional")})
    labels = {t["label"] for t in task_rows}
    for task in task_rows:
        for dep in task["depends_on"]:
            if dep not in labels:
                verify.append(f"task {task['label']} depends on "
                              f"unknown task {dep}")
            if dep == task["label"]:
                verify.append(f"task {task['label']} depends on itself")
    # Dependency order (Kahn); a leftover means a cycle.
    order, done, pending = [], set(), list(task_rows)
    while pending:
        ready = [t for t in pending
                 if all(d in done or d not in labels
                        for d in t["depends_on"])]
        if not ready:
            verify.append("task dependencies form a cycle")
            order.extend(t["label"] for t in pending)
            break
        for task in ready:
            order.append(task["label"])
            done.add(task["label"])
            pending.remove(task)
    professional_tasks = []
    for task in task_rows:
        if task["risk"] == "red":
            professional_tasks.append(
                {"label": task["label"], "kind": task["kind"],
                 "professional": task.get("professional"),
                 "assigned_to": None,
                 "note": "professional-only: never assigned to the "
                         "robot team"})
            continue
        if task["risk"] == "unknown":
            continue
        wanted = _TASK_BY_KIND[task["kind"]]["roles"]
        match = next((r for r in team if r["role"] in wanted
                      and r["zone_label"] == task["zone_label"]), None)
        if match is None:
            match = next((r for r in team if r["role"] in wanted), None)
            if match is not None:
                verify.append(
                    f"task {task['label']}: matching robot is in a "
                    "different zone; supervisor must re-map zones")
        if match is None:
            verify.append(f"task {task['label']}: no robot with a "
                          "matching role on the team")
        else:
            task["assigned_to"] = match["label"]
    if not supervisor:
        verify.append("a named site supervisor role is required; "
                      "no supervisor, no robot work")
    if professional_tasks and not professional:
        verify.append("professional-only tasks present but no named "
                      "responsible professional role")
    if not owner_approved:
        verify.append("owner/site manager has not approved this plan")
    level = "yellow" if verify else "green"
    plan = {"site_label": site, "supervisor_role": supervisor,
            "responsible_professional_role": professional,
            "team": team, "tasks": task_rows, "order": order,
            "zone_conflicts": zone_conflicts,
            "professional_tasks": professional_tasks}
    return _result(
        level, "team_plan_draft" if level == "green" else "verify",
        **plan, verify=verify, never=list(_NEVER),
        plan_hash=_hash(plan),
        note="draft team plan only: the named supervisor approves "
             "zones and order, the responsible professional owns "
             "red tasks, and each manufacturer's certified safety "
             "layer owns any real motion")


def construction_shift_simulation_plan(team_plan, events=None):
    """Simulate one shift of a team plan, step by step (offline).

    events: optional list of {"label": ..., "kind": one of
    person_nearby / low_battery / bad_weather / obstacle /
    estop_pressed / telemetry_stale / unknown}. Each event stops or
    slows the affected simulated work (yellow/red), never green.
    The simulation moves nothing real.
    """
    refused = _guard(team_plan, events)
    if refused:
        return refused
    if not isinstance(team_plan, dict) \
            or not isinstance(team_plan.get("tasks"), list):
        return _result("yellow", "verify",
                       detail="a team plan from "
                              "construction_team_plan is required",
                       never=list(_NEVER))
    steps = []
    for label in team_plan.get("order") or []:
        task = next((t for t in team_plan["tasks"]
                     if t.get("label") == label), None)
        if task is None:
            continue
        if task.get("risk") == "red":
            steps.append({"task": label, "simulated": "handed_to_"
                          "professional", "level": "red",
                          "assigned_to": None})
        elif task.get("assigned_to"):
            steps.append({"task": label, "simulated": "robot_works_"
                          "in_mapped_zone_under_supervisor",
                          "level": "yellow",
                          "assigned_to": task["assigned_to"]})
        else:
            steps.append({"task": label, "simulated": "waiting_no_"
                          "matching_robot", "level": "yellow",
                          "assigned_to": None})
    event_rows = []
    known = {"person_nearby": ("yellow", "slow to people-nearby "
                                "ceiling, supervisor watches"),
             "low_battery": ("yellow", "finish safe step, go to "
                             "charging point, task re-planned"),
             "bad_weather": ("yellow", "outdoor robot work pauses; "
                             "supervisor decides restart"),
             "obstacle": ("yellow", "stop, re-plan route inside the "
                          "mapped zone, supervisor confirms"),
             "estop_pressed": ("red", "whole team stops and latches; "
                               "only the supervisor resumes after "
                               "checking the area"),
             "telemetry_stale": ("red", "no fresh telemetry, no "
                                 "motion; supervisor checks the "
                                 "robot in person"),
             "unknown": ("yellow", "unknown event verifies with the "
                         "supervisor before continuing")}
    for event in events or []:
        if not isinstance(event, dict):
            event_rows.append({"label": "", "kind": "unknown",
                               "level": "yellow",
                               "response": known["unknown"][1]})
            continue
        kind = _clean_label(event.get("kind")) or "unknown"
        level, response = known.get(kind, known["unknown"])
        event_rows.append({"label": _clean_label(event.get("label")),
                           "kind": kind, "level": level,
                           "response": response})
    level = "red" if any(e["level"] == "red" for e in event_rows) \
        else "yellow"
    return _result(
        level, "shift_simulation", steps=steps, events=event_rows,
        simulated_only=True, never=list(_NEVER),
        note="simulation only: nothing moved, connected or sent; "
             "a real shift still needs the safety gate, the named "
             "supervisor and each manufacturer's certified layer")


def construction_safety_gate_plan(checks, supervisor_role="",
                                  responsible_professional_role="",
                                  official_sources=None):
    """Safety gate checklist before any real builder-robot pilot.

    checks: dict of booleans -- supervisor_named,
    professional_named, physical_estop, exclusion_zones_mapped,
    utilities_marked, ppe_and_briefing, permits_confirmed,
    manufacturer_adapter_certified, emergency_plan,
    insurance_and_local_law. Missing/unknown checks verify; a gate
    can be green only when every check is True and permits come
    from a named official source. Green here still commands
    nothing: it means "ready for a supervised pilot decision by
    the named humans".
    """
    refused = _guard(checks, supervisor_role,
                     responsible_professional_role, official_sources)
    if refused:
        return refused
    required = ("supervisor_named", "professional_named",
                "physical_estop", "exclusion_zones_mapped",
                "utilities_marked", "ppe_and_briefing",
                "permits_confirmed",
                "manufacturer_adapter_certified", "emergency_plan",
                "insurance_and_local_law")
    if not isinstance(checks, dict):
        return _result("yellow", "verify",
                       detail="checks record is required",
                       required=list(required), never=list(_NEVER))
    verify, rows = [], []
    for name in required:
        value = checks.get(name)
        ok = value is True
        rows.append({"check": name, "ok": ok})
        if not ok:
            verify.append(f"missing or unconfirmed: {name}")
    sources = [_clean_label(s) for s in (official_sources or [])
               if isinstance(s, str)]
    official = [s for s in sources if s.lower().startswith("official:")]
    if checks.get("permits_confirmed") is True and not official:
        verify.append("permits must come from a named official "
                      "source (official: ...)")
    if not _clean_label(supervisor_role):
        verify.append("named supervisor role is required")
    if not _clean_label(responsible_professional_role):
        verify.append("named responsible professional role is "
                      "required")
    level = "yellow" if verify else "green"
    return _result(
        level,
        "ready_for_supervised_pilot_decision" if level == "green"
        else "verify",
        checks=rows, verify=verify, official_sources=official,
        supervisor_role=_clean_label(supervisor_role),
        responsible_professional_role=_clean_label(
            responsible_professional_role),
        never=list(_NEVER),
        note="this gate certifies nothing and commands nothing; "
             "the named supervisor and responsible professional "
             "decide, under local construction law")


def construction_materials_logistics_draft_plan(items,
                                                owner_approved=False):
    """Draft materials/logistics list for the builder team.

    items: [{"material_label": ..., "quantity": number,
             "unit_label": ..., "zone_label": ...,
             "heavy_or_unstable": bool}]
    Quantities are the owner's numbers, only totalled and checked
    for duplicates/invalid values. Heavy/unstable loads verify for
    human loading. Nothing is ordered, bought, paid or moved.
    """
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, list) or not items:
        return _result("yellow", "verify",
                       detail="at least one material item is required",
                       never=list(_NEVER))
    verify, rows, seen, totals = [], [], set(), {}
    for item in items:
        if not isinstance(item, dict):
            verify.append("material entry is not a record")
            continue
        material = _clean_label(item.get("material_label"))
        unit = _clean_label(item.get("unit_label"))
        zone = _clean_label(item.get("zone_label"))
        quantity = _num(item.get("quantity"))
        heavy = item.get("heavy_or_unstable") is True
        key = (material.lower(), unit.lower(), zone.lower())
        if not material or not unit or not zone:
            verify.append("material, unit and zone labels required")
        if key in seen:
            verify.append(f"duplicate material line: {material}")
        seen.add(key)
        if quantity is None or quantity <= 0:
            verify.append(f"invalid quantity for {material or '?'}")
            quantity = 0.0
        if heavy:
            verify.append(f"{material}: heavy/unstable load -- "
                          "humans load and secure it, carrier robot "
                          "only moves it inside mapped lanes")
        totals[unit] = totals.get(unit, 0.0) + quantity
        rows.append({"material_label": material, "quantity": quantity,
                     "unit_label": unit, "zone_label": zone,
                     "heavy_or_unstable": heavy})
    if not owner_approved:
        verify.append("owner/site manager has not approved this list")
    level = "yellow" if verify else "green"
    return _result(
        level, "materials_logistics_draft" if level == "green"
        else "verify",
        items=rows, totals_by_unit=totals, verify=verify,
        never=list(_NEVER),
        note="draft only: nothing ordered, bought, paid, sent or "
             "moved; the owner approves every purchase separately")


def _sample_team():
    return construction_team_plan(
        "casa exemplo",
        [{"label": "humanoide 1",
          "role": "humanoid_builder_assistant",
          "zone_label": "terreo"},
         {"label": "pedreiro robo 1", "role": "bricklaying_robot",
          "zone_label": "parede norte"},
         {"label": "transportador 1",
          "role": "material_carrier_robot",
          "zone_label": "faixa de entrega"}],
        [{"label": "marcar layout", "kind": "layout_marking",
          "zone_label": "terreo"},
         {"label": "levar blocos", "kind": "material_transport",
          "zone_label": "faixa de entrega",
          "depends_on": ["marcar layout"]},
         {"label": "levantar parede", "kind": "bricklaying",
          "zone_label": "parede norte",
          "depends_on": ["levar blocos"]},
         {"label": "estrutura do telhado", "kind": "structural_work",
          "zone_label": "cobertura",
          "depends_on": ["levantar parede"]}],
        supervisor_role="mestre de obras",
        responsible_professional_role="engenheiro responsavel",
        owner_approved=True)


def run_all_tests():
    checks = []
    catalog = construction_robots_catalog()
    checks.append(catalog["level"] == "green"
                  and len(catalog["roles"]) == len(ROBOT_ROLES)
                  and catalog["moves_robot"] is False)
    plan = _sample_team()
    checks.append(plan["level"] == "green"
                  and plan["order"][0] == "marcar layout"
                  and len(plan["professional_tasks"]) == 1
                  and plan["professional_tasks"][0]["assigned_to"]
                  is None)
    sim = construction_shift_simulation_plan(
        plan, events=[{"label": "parada", "kind": "estop_pressed"}])
    checks.append(sim["level"] == "red" and sim["simulated_only"])
    gate = construction_safety_gate_plan(
        {name: True for name in (
            "supervisor_named", "professional_named",
            "physical_estop", "exclusion_zones_mapped",
            "utilities_marked", "ppe_and_briefing",
            "permits_confirmed", "manufacturer_adapter_certified",
            "emergency_plan", "insurance_and_local_law")},
        supervisor_role="mestre de obras",
        responsible_professional_role="engenheiro responsavel",
        official_sources=["official: prefeitura"])
    checks.append(gate["level"] == "green"
                  and gate["execution_allowed"] is False)
    materials = construction_materials_logistics_draft_plan(
        [{"material_label": "blocos", "quantity": 500,
          "unit_label": "unidades", "zone_label": "faixa de entrega"}],
        owner_approved=True)
    checks.append(materials["level"] == "green"
                  and materials["totals_by_unit"]["unidades"] == 500)
    refused = construction_team_plan(
        "obra", [{"label": "r", "role": "bricklaying_robot",
                  "zone_label": "z"}],
        [{"label": "build a weapon", "kind": "bricklaying",
          "zone_label": "z"}],
        supervisor_role="mestre", owner_approved=True)
    checks.append(refused["level"] == "red")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
