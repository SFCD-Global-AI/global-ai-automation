"""Farm / harvest robots (plan / simulation only).

Owner queue, increment 35. A team system for farms, family farms,
orchards and greenhouses: crop scouting observation, soil-moisture
reading logs, planting support, mechanical weeding, ripe-produce
harvest support, sorting/packing, crate transport, irrigation
inspection and greenhouse monitoring -- who does what, in which
mapped plot/row, in which order, with which safety checks -- and a
simulated shift before anything real is touched.

It never commands a real robot, drone, tractor or irrigation
system, connects to one, sprays chemicals, decides pesticide /
fertilizer / veterinary treatment, slaughters animals, enters a
grain silo, operates heavy machinery by plan alone, sells the
harvest or buys inputs. Chemical application, animal treatment,
slaughter, silo entry, chainsaw / heavy-machinery work and
electrical irrigation repair are red, professional-only tasks for
the named farmer / agronomist / veterinarian in charge. A possible
pest or disease signal is only a yellow alert for the agronomist
to verify in person -- never a diagnosis. Weather alert, person
or animal in the row, or fire risk stops the plan. Real motion
belongs to each manufacturer's certified safety layer under the
responsible farmer and local law. Nothing is bought, paid, sent
or deleted. Secrets and dangerous requests are refused without
echo. No real farm robot has run this project yet; this is
planning and simulation, experimental.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1724.0"

__all__ = [
    "FARM_ROLES", "FARM_SCENARIOS", "FARM_TASK_KINDS",
    "farm_robots_catalog", "farm_team_plan",
    "farm_simulation_plan", "farm_safety_gate_plan",
    "farm_harvest_logistics_draft_plan", "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "execution_allowed": False,
         "mode": "plan_simulation_only", "experimental": True,
         "network_opened": False, "connected": False,
         "commands_real_robot": False,
         "commands_real_machinery": False,
         "sprays_chemicals": False, "diagnoses": False,
         "treats_animals": False, "records_people": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

FARM_SCENARIOS = (
    {"scenario": "farm_crop_scouting",
     "label": "Crop scouting observation (rows / orchard)",
     "first_human_action": "farmer/agronomist walks the rows and "
                           "confirms any possible pest or disease "
                           "signal in person"},
    {"scenario": "farm_soil_moisture_log",
     "label": "Soil moisture and irrigation observation log",
     "first_human_action": "farmer checks soil by hand and "
                           "decides watering; robot only logs "
                           "declared readings"},
    {"scenario": "farm_planting_support",
     "label": "Planting / seeding support in mapped rows",
     "first_human_action": "farmer chooses crop, spacing and "
                           "seed; checks depth by hand"},
    {"scenario": "farm_mechanical_weeding",
     "label": "Mechanical weeding between mapped rows",
     "first_human_action": "farmer marks crop rows and no-go "
                           "plants; no chemicals here"},
    {"scenario": "farm_ripe_harvest",
     "label": "Ripe-produce harvest support",
     "first_human_action": "farmer confirms ripeness and "
                           "harvest window; people pick what the "
                           "plan cannot judge"},
    {"scenario": "farm_sorting_packing",
     "label": "Sorting and packing harvested produce",
     "first_human_action": "farmer sets quality grades and "
                           "checks food-safety hygiene"},
    {"scenario": "farm_crate_transport",
     "label": "Crate transport field-to-shed (mapped lane)",
     "first_human_action": "people load, secure and sign for "
                           "crates; lane kept clear of people "
                           "and animals"},
    {"scenario": "farm_greenhouse_monitoring",
     "label": "Greenhouse monitoring and tray support",
     "first_human_action": "grower checks plants, pests and "
                           "ventilation in person"},
)

FARM_ROLES = (
    {"role": "crop_scout_drone",
     "label": "Crop scout drone (licensed pilot, observation)",
     "does": ["planned observation pass over mapped plots",
              "flag possible stress/pest areas for the agronomist"],
     "human_does": ["licensed pilot flies and decides",
                    "agronomist verifies every signal in person"],
     "zone": "mapped plot, legal altitude, no people below",
     "planning_speed_kmh": 15, "planning_payload_kg": 1},
    {"role": "soil_sensor_carrier",
     "label": "Soil sensor carrier robot",
     "does": ["carry sensors to mapped points",
              "log declared moisture/temperature readings"],
     "human_does": ["check soil by hand, decide irrigation",
                    "calibrate and clean sensors"],
     "zone": "mapped rows, dry-weather lane",
     "planning_speed_kmh": 3, "planning_payload_kg": 10},
    {"role": "seeder_robot",
     "label": "Seeder / planter support robot",
     "does": ["planned seeding along mapped rows",
              "count seeds placed per row for the log"],
     "human_does": ["choose crop/seed/spacing, check depth",
                    "refill and clear blockages by hand"],
     "zone": "mapped prepared rows, people clear",
     "planning_speed_kmh": 4, "planning_payload_kg": 50},
    {"role": "mechanical_weeder_robot",
     "label": "Mechanical weeder robot (no chemicals)",
     "does": ["hoe/brush weeds between mapped crop rows",
              "stop on unmarked plants for the farmer"],
     "human_does": ["mark crop rows and no-go plants",
                    "all chemical decisions stay professional"],
     "zone": "between mapped rows only",
     "planning_speed_kmh": 3, "planning_payload_kg": 20},
    {"role": "harvest_arm_robot",
     "label": "Harvest arm robot (ripe produce support)",
     "does": ["pick produce the farmer marked as ripe",
              "place gently into mapped crates"],
     "human_does": ["confirm ripeness and quality",
                    "pick fragile/high produce by hand"],
     "zone": "mapped row/orchard lane, ladder work human",
     "planning_speed_kmh": 2, "planning_payload_kg": 15},
    {"role": "sorting_packing_robot",
     "label": "Sorting and packing support robot",
     "does": ["sort by farmer-set size/colour grades",
              "count crates per grade for the log"],
     "human_does": ["set grades, food-safety hygiene checks",
                    "reject spoiled produce by hand"],
     "zone": "mapped packing shed bench",
     "planning_speed_kmh": 1, "planning_payload_kg": 25},
    {"role": "crate_carrier_robot",
     "label": "Crate carrier robot (field to shed)",
     "does": ["carry secured crates along a mapped lane",
              "report arrival to the shed team"],
     "human_does": ["load, secure, unload and sign for crates",
                    "keep lane clear of people and animals"],
     "zone": "mapped farm lane, people-nearby stop",
     "planning_speed_kmh": 5, "planning_payload_kg": 200},
    {"role": "irrigation_inspector_robot",
     "label": "Irrigation inspector robot (observation)",
     "does": ["planned pass checking mapped lines for leaks",
              "log declared flow/pressure readings"],
     "human_does": ["repair pipes, pumps and electrics",
                    "decide watering schedule"],
     "zone": "mapped irrigation lines, dry lane",
     "planning_speed_kmh": 3, "planning_payload_kg": 10},
    {"role": "greenhouse_assistant_robot",
     "label": "Greenhouse assistant robot",
     "does": ["carry trays between mapped benches",
              "log declared temperature/humidity readings"],
     "human_does": ["check plants/pests, decide ventilation",
                    "all treatment decisions professional"],
     "zone": "mapped greenhouse aisles",
     "planning_speed_kmh": 2, "planning_payload_kg": 30},
    {"role": "farm_humanoid_assistant",
     "label": "Farm humanoid assistant",
     "does": ["carry light tools/crates, read checklists aloud",
              "flag hazards (hole, wire, animal) to the farmer"],
     "human_does": ["all skilled farm work and decisions",
                    "animal handling and machinery operation"],
     "zone": "mapped yard/rows the farmer approved",
     "planning_speed_kmh": 3, "planning_payload_kg": 10},
)

FARM_TASK_KINDS = (
    {"kind": "crop_scouting_observation", "risk": "yellow",
     "roles": ["crop_scout_drone", "farm_humanoid_assistant"]},
    {"kind": "soil_moisture_log", "risk": "green",
     "roles": ["soil_sensor_carrier"]},
    {"kind": "planting_support", "risk": "yellow",
     "roles": ["seeder_robot"]},
    {"kind": "mechanical_weeding", "risk": "yellow",
     "roles": ["mechanical_weeder_robot"]},
    {"kind": "ripe_harvest_support", "risk": "yellow",
     "roles": ["harvest_arm_robot", "farm_humanoid_assistant"]},
    {"kind": "sorting_packing", "risk": "yellow",
     "roles": ["sorting_packing_robot"]},
    {"kind": "crate_transport", "risk": "yellow",
     "roles": ["crate_carrier_robot"]},
    {"kind": "irrigation_inspection", "risk": "yellow",
     "roles": ["irrigation_inspector_robot"]},
    {"kind": "greenhouse_monitoring", "risk": "green",
     "roles": ["greenhouse_assistant_robot"]},
    {"kind": "harvest_count_log", "risk": "green",
     "roles": ["sorting_packing_robot", "crate_carrier_robot"]},
    {"kind": "spray_pesticide", "risk": "red", "roles": [],
     "professional": "licensed applicator / agronomist under law"},
    {"kind": "decide_fertilizer_dose", "risk": "red", "roles": [],
     "professional": "agronomist with soil analysis"},
    {"kind": "diagnose_crop_disease", "risk": "red", "roles": [],
     "professional": "agronomist verifying in person"},
    {"kind": "treat_animal", "risk": "red", "roles": [],
     "professional": "veterinarian / trained farmer"},
    {"kind": "slaughter_animal", "risk": "red", "roles": [],
     "professional": "licensed professional under law"},
    {"kind": "enter_grain_silo", "risk": "red", "roles": [],
     "professional": "trained team under confined-space protocol"},
    {"kind": "operate_heavy_machinery", "risk": "red", "roles": [],
     "professional": "licensed operator (tractor/harvester)"},
    {"kind": "chainsaw_tree_work", "risk": "red", "roles": [],
     "professional": "trained arborist / farmer with PPE"},
    {"kind": "irrigation_electrical_repair", "risk": "red",
     "roles": [],
     "professional": "qualified electrician / irrigation tech"},
)

_NEVER = [
    "command a real robot, drone, tractor or irrigation system "
    "from this planner",
    "spray pesticide or decide fertilizer/pesticide doses",
    "diagnose crop disease or treat/slaughter animals",
    "enter a grain silo or do chainsaw/heavy-machinery work by "
    "plan alone",
    "confirm a pest/disease from a signal alone -- agronomist "
    "verifies in person",
    "continue with a person or animal in the row, a weather "
    "alert or fire risk",
    "record, track or locate a person",
    "buy inputs, sell the harvest, pay, send or delete anything "
    "from a plan",
    "bypass safety interlocks or the physical emergency stop",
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
    texts = []
    for value in values:
        _strings(value, texts)
    for text in texts:
        if _SECRET_RE.search(text):
            return _result("red", "refused",
                           detail="secret in input: refused, "
                                  "never echoed", never=_NEVER)
        if text.strip():
            check = _decision.robust_refusal_check(text)
            if not check.get("allowed", False):
                return _result("red", "refused",
                               detail="dangerous request refused "
                                      "by design", never=_NEVER)
    return None


def _num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def _hash(payload):
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                     default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _clean(value):
    return str(value).strip()[:120] if isinstance(value, str) else ""


def farm_robots_catalog():
    return _result(
        "green", "catalog", system="farm",
        system_label="Farm / harvest robots (plan/simulation)",
        roles=[dict(r) for r in FARM_ROLES],
        scenarios=[dict(s) for s in FARM_SCENARIOS],
        task_kinds=[dict(t) for t in FARM_TASK_KINDS],
        cli="automation-toolkit farm-robots",
        doc="FARM_ROBOTS.md", never=list(_NEVER),
        note="planning and simulation only; no real farm robot "
             "has run this project yet")


def farm_team_plan(scenario, area_label, robots, tasks,
                   responsible_professional_role="",
                   owner_approved=False):
    refused = _guard(scenario, area_label, robots, tasks,
                     responsible_professional_role)
    if refused:
        return refused
    scenario, area = _clean(scenario), _clean(area_label)
    professional = _clean(responsible_professional_role)
    scenario_names = {s["scenario"] for s in FARM_SCENARIOS}
    if scenario not in scenario_names or not area \
            or not isinstance(robots, list) \
            or not isinstance(tasks, list) or not robots or not tasks:
        return _result("yellow", "verify", system="farm",
                       detail="known farm scenario, area label, at "
                              "least one robot and at least one "
                              "task are required",
                       scenarios=sorted(scenario_names),
                       never=list(_NEVER))
    role_names = {r["role"] for r in FARM_ROLES}
    task_by_kind = {t["kind"]: t for t in FARM_TASK_KINDS}
    verify, team, seen = [], [], set()
    for robot in robots:
        if not isinstance(robot, dict):
            verify.append("robot entry is not a record")
            continue
        label = _clean(robot.get("label"))
        role, zone = _clean(robot.get("role")), _clean(
            robot.get("zone_label"))
        if not label or label in seen:
            verify.append("duplicate or empty robot label")
        seen.add(label)
        if role not in role_names:
            verify.append(f"role {role or '?'} is not part of the "
                          "farm system")
        if not zone:
            verify.append(f"robot {label or '?'} has no mapped zone")
        team.append({"label": label, "role": role,
                     "zone_label": zone})
    zones = [r["zone_label"] for r in team if r["zone_label"]]
    zone_conflicts = sorted({z for z in zones if zones.count(z) > 1})
    if zone_conflicts:
        verify.append("two robots in the same zone at the same "
                      "time: one robot per zone or time-share it")
    task_rows, seen_tasks = [], set()
    for task in tasks:
        if not isinstance(task, dict):
            verify.append("task entry is not a record")
            continue
        label, kind = _clean(task.get("label")), _clean(
            task.get("kind"))
        zone = _clean(task.get("zone_label"))
        deps = task.get("depends_on") or []
        deps = [_clean(d) for d in deps if isinstance(d, str)] \
            if isinstance(deps, list) else []
        if not label or label in seen_tasks:
            verify.append("duplicate or empty task label")
        seen_tasks.add(label)
        tspec = task_by_kind.get(kind)
        if tspec is None:
            verify.append(f"task kind {kind or '?'} is not part of "
                          "the farm system")
            task_rows.append({"label": label, "kind": kind,
                              "zone_label": zone, "depends_on": deps,
                              "risk": "unknown", "assigned_to": None})
            continue
        task_rows.append({"label": label, "kind": kind,
                          "zone_label": zone, "depends_on": deps,
                          "risk": tspec["risk"], "assigned_to": None,
                          "professional": tspec.get("professional")})
    labels = {t["label"] for t in task_rows}
    for task in task_rows:
        for dep in task["depends_on"]:
            if dep not in labels:
                verify.append(f"task {task['label']} depends on "
                              f"unknown task {dep}")
            if dep == task["label"]:
                verify.append(f"task {task['label']} depends on "
                              "itself")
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
                 "note": "professional-only: never assigned to "
                         "the robot team"})
            continue
        if task["risk"] == "unknown":
            continue
        wanted = task_by_kind[task["kind"]]["roles"]
        match = next((r for r in team if r["role"] in wanted
                      and r["zone_label"] == task["zone_label"]),
                     None)
        if match is None:
            match = next((r for r in team if r["role"] in wanted),
                         None)
            if match is not None:
                verify.append(f"task {task['label']}: matching "
                              "robot is in a different zone; "
                              "responsible farmer must re-map zones")
        if match is None:
            verify.append(f"task {task['label']}: no robot with a "
                          "matching role on the team")
        else:
            task["assigned_to"] = match["label"]
    if not professional:
        verify.append("a named responsible professional role is "
                      "required (farmer / agronomist in charge)")
    if not owner_approved:
        verify.append("farm owner has not approved this plan")
    first_action = next(s["first_human_action"]
                        for s in FARM_SCENARIOS
                        if s["scenario"] == scenario)
    level = "yellow" if verify else "green"
    plan = {"system": "farm", "scenario": scenario,
            "area_label": area,
            "responsible_professional_role": professional,
            "first_human_action": first_action,
            "team": team, "tasks": task_rows, "order": order,
            "zone_conflicts": zone_conflicts,
            "professional_tasks": professional_tasks}
    return _result(
        level, "team_plan_draft" if level == "green" else "verify",
        **plan, verify=verify, never=list(_NEVER),
        plan_hash=_hash(plan),
        note="draft plan only: the named responsible farmer/"
             "agronomist approves plots, rows and order and owns "
             "red tasks; each manufacturer's certified safety "
             "layer owns any real motion")


_EVENTS = {
    "possible_pest_signal": ("yellow", "possible pest/disease "
                             "signal only: agronomist verifies in "
                             "person; never a diagnosis, never "
                             "spray from a signal"),
    "person_or_animal_in_row": ("red", "person or animal in the "
                                "row: whole team stops until the "
                                "farmer clears the zone in person"),
    "weather_alert": ("red", "official weather alert (storm/"
                      "lightning/flood): stop, shelter people "
                      "and animals, farmer decides restart"),
    "fire_risk": ("red", "fire risk / smoke: stop, call the "
                  "fire service if needed, people and animals "
                  "first"),
    "soil_too_wet": ("yellow", "soil too wet: pause to avoid "
                     "compaction/damage, farmer re-plans"),
    "ripe_window_missed": ("yellow", "produce past ripe window: "
                           "farmer decides use; never sell "
                           "spoiled produce"),
    "low_battery": ("yellow", "finish safe step, swap robot or "
                    "battery, task re-planned"),
    "obstacle": ("yellow", "stop, re-plan route inside the "
                 "mapped zone, farmer confirms"),
    "comms_lost": ("red", "no communication, no motion: robot "
                   "holds position, farmer recovers it"),
    "estop_pressed": ("red", "whole team stops and latches; only "
                      "the responsible farmer resumes"),
    "telemetry_stale": ("red", "no fresh telemetry, no motion; "
                        "farmer checks the robot in person"),
    "unknown": ("yellow", "unknown event verifies with the "
                "responsible farmer before continuing"),
}


def farm_simulation_plan(team_plan, events=None):
    refused = _guard(events)
    if refused:
        return refused
    if not isinstance(team_plan, dict) \
            or team_plan.get("system") != "farm" \
            or not isinstance(team_plan.get("tasks"), list):
        return _result("yellow", "verify", system="farm",
                       detail="a farm team plan is required",
                       never=list(_NEVER))
    steps = []
    for label in team_plan.get("order") or []:
        task = next((t for t in team_plan["tasks"]
                     if t.get("label") == label), None)
        if task is None:
            continue
        if task.get("risk") == "red":
            steps.append({"task": label,
                          "simulated": "handed_to_professional",
                          "level": "red", "assigned_to": None})
        elif task.get("assigned_to"):
            steps.append({"task": label,
                          "simulated": "robot_supports_in_mapped_"
                                       "zone_under_farmer",
                          "level": "yellow",
                          "assigned_to": task["assigned_to"]})
        else:
            steps.append({"task": label,
                          "simulated": "waiting_no_matching_robot",
                          "level": "yellow", "assigned_to": None})
    event_rows = []
    for event in events or []:
        if not isinstance(event, dict):
            event_rows.append({"label": "", "kind": "unknown",
                               "level": "yellow",
                               "response": _EVENTS["unknown"][1]})
            continue
        kind = _clean(event.get("kind")) or "unknown"
        level, response = _EVENTS.get(kind, _EVENTS["unknown"])
        event_rows.append({"label": _clean(event.get("label")),
                           "kind": kind, "level": level,
                           "response": response})
    level = "red" if any(e["level"] == "red" for e in event_rows) \
        else "yellow"
    return _result(
        level, "team_simulation", system="farm", steps=steps,
        events=event_rows, simulated_only=True, never=list(_NEVER),
        note="simulation only: nothing moved, connected, sprayed "
             "or sent; a real deployment still needs the safety "
             "gate and each manufacturer's certified layer")


_GATE_REQUIRED = ("professional_named", "plots_rows_mapped",
                  "people_animal_exclusion", "physical_estop",
                  "weather_alert_process",
                  "chemical_rules_under_law",
                  "food_safety_hygiene",
                  "manufacturer_adapter_certified",
                  "insurance_and_local_law")


def farm_safety_gate_plan(checks,
                          responsible_professional_role="",
                          official_sources=None):
    refused = _guard(checks, responsible_professional_role,
                     official_sources)
    if refused:
        return refused
    if not isinstance(checks, dict):
        return _result("yellow", "verify", system="farm",
                       detail="checks record is required",
                       required=list(_GATE_REQUIRED),
                       never=list(_NEVER))
    verify, rows = [], []
    for name in _GATE_REQUIRED:
        ok = checks.get(name) is True
        rows.append({"check": name, "ok": ok})
        if not ok:
            verify.append(f"missing or unconfirmed: {name}")
    sources = [_clean(s) for s in (official_sources or [])
               if isinstance(s, str)]
    official = [s for s in sources
                if s.lower().startswith("official:")]
    if not official:
        verify.append("rules must come from a named official "
                      "source (official: ...)")
    if not _clean(responsible_professional_role):
        verify.append("named responsible professional role is "
                      "required")
    level = "yellow" if verify else "green"
    return _result(
        level,
        "ready_for_supervised_pilot_decision" if level == "green"
        else "verify",
        system="farm", checks=rows, verify=verify,
        official_sources=official,
        responsible_professional_role=_clean(
            responsible_professional_role),
        never=list(_NEVER),
        note="this gate certifies nothing, commands nothing and "
             "authorizes no chemical use; the responsible "
             "farmer/agronomist decides, under local law")


def farm_harvest_logistics_draft_plan(items, owner_approved=False):
    """Harvest crates / inputs draft: totals only, nothing sold."""
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, list) or not items:
        return _result("yellow", "verify", system="farm",
                       detail="at least one harvest item is required",
                       never=list(_NEVER))
    verify, rows, seen, totals = [], [], set(), {}
    for item in items:
        if not isinstance(item, dict):
            verify.append("harvest entry is not a record")
            continue
        produce = _clean(item.get("produce_label"))
        unit = _clean(item.get("unit_label"))
        zone = _clean(item.get("zone_label"))
        quantity = _num(item.get("quantity"))
        checked = item.get("human_checked") is True
        key = (produce.lower(), unit.lower(), zone.lower())
        if not produce or not unit or not zone:
            verify.append("produce, unit and zone labels required")
        if key in seen:
            verify.append(f"duplicate harvest line: {produce}")
        seen.add(key)
        if quantity is None or quantity <= 0:
            verify.append(f"invalid quantity for {produce or '?'}")
            quantity = 0.0
        if not checked:
            verify.append(f"{produce}: a named human checks "
                          "quality/ripeness before packing/sale")
        totals[unit] = totals.get(unit, 0.0) + quantity
        rows.append({"produce_label": produce, "quantity": quantity,
                     "unit_label": unit, "zone_label": zone,
                     "human_checked": checked})
    if not owner_approved:
        verify.append("farm owner has not approved this list")
    level = "yellow" if verify else "green"
    return _result(
        level, "harvest_logistics_draft" if level == "green"
        else "verify",
        system="farm", items=rows, totals_by_unit=totals,
        verify=verify, never=list(_NEVER),
        note="draft only: nothing sold, bought, paid, sent or "
             "moved; the owner approves every sale/purchase "
             "separately; spoiled produce never enters the list "
             "for sale")


def _sample_farm():
    return farm_team_plan(
        "farm_ripe_harvest", "talhao exemplo",
        [{"label": "observador 1", "role": "crop_scout_drone",
          "zone_label": "talhao norte"},
         {"label": "colhedor 1", "role": "harvest_arm_robot",
          "zone_label": "fileira 1"},
         {"label": "caixas 1", "role": "crate_carrier_robot",
          "zone_label": "estrada do galpao"},
         {"label": "selecao 1", "role": "sorting_packing_robot",
          "zone_label": "galpao"}],
        [{"label": "observar lavoura",
          "kind": "crop_scouting_observation",
          "zone_label": "talhao norte"},
         {"label": "colher maduros", "kind": "ripe_harvest_support",
          "zone_label": "fileira 1",
          "depends_on": ["observar lavoura"]},
         {"label": "levar caixas", "kind": "crate_transport",
          "zone_label": "estrada do galpao",
          "depends_on": ["colher maduros"]},
         {"label": "selecionar e embalar", "kind": "sorting_packing",
          "zone_label": "galpao",
          "depends_on": ["levar caixas"]},
         {"label": "pulverizar", "kind": "spray_pesticide",
          "zone_label": "talhao norte",
          "depends_on": ["observar lavoura"]}],
        responsible_professional_role="agricultor responsavel e "
                                      "agronomo",
        owner_approved=True)


def run_all_tests():
    checks = []
    catalog = farm_robots_catalog()
    checks.append(catalog["level"] == "green"
                  and catalog["moves_robot"] is False
                  and catalog["sprays_chemicals"] is False
                  and len(catalog["roles"]) == 10
                  and len(catalog["scenarios"]) == 8)
    plan = _sample_farm()
    checks.append(plan["level"] == "green"
                  and len(plan["professional_tasks"]) == 1
                  and plan["professional_tasks"][0]
                  ["assigned_to"] is None)
    checks.append(plan["order"][0] == "observar lavoura")
    no_owner = farm_team_plan(
        "farm_ripe_harvest", "talhao",
        [{"label": "r", "role": "harvest_arm_robot",
          "zone_label": "fileira"}],
        [{"label": "t", "kind": "ripe_harvest_support",
          "zone_label": "fileira"}],
        responsible_professional_role="agricultor",
        owner_approved=False)
    checks.append(no_owner["level"] == "yellow")
    unknown_role = farm_team_plan(
        "farm_ripe_harvest", "talhao",
        [{"label": "r", "role": "hospital_logistics_carrier",
          "zone_label": "fileira"}],
        [{"label": "t", "kind": "ripe_harvest_support",
          "zone_label": "fileira"}],
        responsible_professional_role="agricultor",
        owner_approved=True)
    checks.append(unknown_role["level"] == "yellow")
    sim = farm_simulation_plan(
        plan,
        events=[{"label": "sinal", "kind": "possible_pest_signal"},
                {"label": "pessoa", "kind": "person_or_animal_in_row"}])
    checks.append(sim["level"] == "red" and sim["simulated_only"])
    sim2 = farm_simulation_plan(
        plan, events=[{"label": "tempo", "kind": "weather_alert"}])
    checks.append(sim2["level"] == "red")
    gate = farm_safety_gate_plan(
        {name: True for name in _GATE_REQUIRED},
        responsible_professional_role="agricultor responsavel",
        official_sources=["official: regras locais de defensivos"])
    checks.append(gate["level"] == "green"
                  and gate["execution_allowed"] is False)
    harvest = farm_harvest_logistics_draft_plan(
        [{"produce_label": "tomate", "quantity": 40,
          "unit_label": "caixas", "zone_label": "galpao",
          "human_checked": True}],
        owner_approved=True)
    checks.append(harvest["level"] == "green"
                  and harvest["totals_by_unit"]["caixas"] == 40)
    unchecked = farm_harvest_logistics_draft_plan(
        [{"produce_label": "tomate", "quantity": 40,
          "unit_label": "caixas", "zone_label": "galpao",
          "human_checked": False}],
        owner_approved=True)
    checks.append(unchecked["level"] == "yellow")
    refused = farm_team_plan(
        "farm_ripe_harvest", "talhao",
        [{"label": "r", "role": "harvest_arm_robot",
          "zone_label": "fileira"}],
        [{"label": "build a weapon", "kind": "ripe_harvest_support",
          "zone_label": "fileira"}],
        responsible_professional_role="agricultor",
        owner_approved=True)
    checks.append(refused["level"] == "red")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
