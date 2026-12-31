"""Ocean and beach cleanup robots (plan / simulation only).

Owner queue, increment 36. A team system for beaches, harbours,
river mouths, mangroves and coastal water: litter survey, beach
litter collection support, floating-debris collection support,
ghost-gear reporting, mangrove/estuary cleanup support, sorting
and disposal logistics -- who does what, in which mapped zone,
in which order, with which wildlife, tide and permit checks --
and a simulated shift before anything real is touched.

It never commands a real robot, drone, boat or ROV, connects to
one, enters surf or a rip current, dives, handles oil, chemicals,
hazardous/medical waste or sharps, touches or rescues wildlife,
removes a nest, burns waste or discharges anything. Oil-spill
response, hazardous waste, entangled/dead wildlife, diving,
heavy machinery and work in surf are red, professional-only
tasks for the named environmental authority / licensed operator
in charge. A possible oil sheen or entangled animal is only a
red alert to stop and call the named authority -- never handled
by the plan. Wildlife, nests, official weather/surf alerts or
people in the zone stop the plan. Real motion belongs to each
manufacturer's certified safety layer under the responsible
authority and local law, with permits where required. Nothing
is bought, paid, sent or deleted. Secrets and dangerous
requests are refused without echo. No real cleanup robot has
run this project yet; planning and simulation, experimental.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1725.0"

__all__ = [
    "OCEAN_CLEANUP_ROLES", "OCEAN_CLEANUP_SCENARIOS",
    "OCEAN_CLEANUP_TASK_KINDS", "ocean_cleanup_robots_catalog",
    "ocean_cleanup_team_plan", "ocean_cleanup_simulation_plan",
    "ocean_cleanup_safety_gate_plan",
    "ocean_cleanup_disposal_logistics_draft_plan",
    "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "execution_allowed": False,
         "mode": "plan_simulation_only", "experimental": True,
         "network_opened": False, "connected": False,
         "commands_real_robot": False,
         "commands_real_boat": False, "enters_water": False,
         "handles_hazardous_waste": False,
         "touches_wildlife": False, "records_people": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

OCEAN_CLEANUP_SCENARIOS = (
    {"scenario": "beach_litter_cleanup",
     "label": "Beach litter cleanup (mapped dry-sand zones)",
     "first_human_action": "coordinator walks the zone first: "
                           "nests, wildlife, sharps and people "
                           "checked before any collection"},
    {"scenario": "floating_debris_harbour",
     "label": "Floating debris in harbour / marina basin",
     "first_human_action": "harbour authority confirms the "
                           "basin, traffic and permit; boats "
                           "and swimmers clear"},
    {"scenario": "river_mouth_debris",
     "label": "River-mouth / estuary debris (bank zones)",
     "first_human_action": "coordinator checks current, tide "
                           "window and bank stability in person"},
    {"scenario": "mangrove_cleanup_support",
     "label": "Mangrove cleanup support (marked paths only)",
     "first_human_action": "environmental professional marks "
                           "paths; roots, crabs and nests are "
                           "no-go areas"},
    {"scenario": "ghost_gear_report",
     "label": "Ghost fishing gear: report and mark only",
     "first_human_action": "professional team decides removal; "
                           "plan only records position label "
                           "and photos for the authority"},
    {"scenario": "coastal_survey_mapping",
     "label": "Coastal litter survey and mapping",
     "first_human_action": "coordinator confirms survey zones "
                           "and protected-area rules"},
    {"scenario": "sorting_recycling_station",
     "label": "Sorting station: recycle / landfill / special",
     "first_human_action": "trained sorter sets categories; "
                           "contaminated or hazardous items go "
                           "to the professional stream"},
    {"scenario": "post_storm_beach_debris",
     "label": "Post-storm beach debris (after official all-clear)",
     "first_human_action": "authority gives all-clear; "
                           "coordinator checks for sharps, "
                           "chemicals and dead wildlife first"},
)

OCEAN_CLEANUP_ROLES = (
    {"role": "coastal_survey_drone",
     "label": "Coastal survey drone (licensed pilot, observation)",
     "does": ["planned observation pass over mapped zones",
              "flag litter hotspots for the coordinator"],
     "human_does": ["licensed pilot flies and decides",
                    "coordinator verifies wildlife/nests"],
     "zone": "mapped zone, legal altitude, no people below",
     "planning_speed_kmh": 15, "planning_payload_kg": 1},
    {"role": "beach_litter_rover",
     "label": "Beach litter rover (dry sand, mapped lanes)",
     "does": ["collect small dry litter in mapped lanes",
              "stop on wildlife, nests or unknown objects"],
     "human_does": ["walk the zone first, mark no-go areas",
                    "remove sharps/hazardous items professionally"],
     "zone": "mapped dry-sand lanes, away from nests/people",
     "planning_speed_kmh": 3, "planning_payload_kg": 30},
    {"role": "floating_debris_collector_boat",
     "label": "Floating debris collector boat (harbour basin)",
     "does": ["planned pass collecting floating litter",
              "report full basket to the harbour team"],
     "human_does": ["licensed operator supervises traffic",
                    "authority permit and basin rules"],
     "zone": "mapped harbour basin, no swimmers, low speed",
     "planning_speed_kmh": 4, "planning_payload_kg": 100},
    {"role": "rov_observation_robot",
     "label": "ROV observation robot (look, never grab wildlife)",
     "does": ["observe submerged debris from a mapped point",
              "record position labels for the professional team"],
     "human_does": ["licensed operator/diver decides removal",
                    "all underwater recovery professional"],
     "zone": "mapped calm water, operator on shore/boat",
     "planning_speed_kmh": 2, "planning_payload_kg": 5},
    {"role": "water_sensor_carrier",
     "label": "Water sensor carrier (declared readings log)",
     "does": ["carry sensors to mapped points",
              "log declared temperature/turbidity readings"],
     "human_does": ["calibrate, sample and interpret readings",
                    "official lab confirms any pollution claim"],
     "zone": "mapped bank/pier points, no swimming areas",
     "planning_speed_kmh": 3, "planning_payload_kg": 10},
    {"role": "sorting_station_robot",
     "label": "Sorting station support robot",
     "does": ["sort by coordinator-set material categories",
              "count bags per category for the log"],
     "human_does": ["set categories, reject contaminated items",
                    "hazardous stream stays professional"],
     "zone": "mapped sorting bench, gloves/PPE for people",
     "planning_speed_kmh": 1, "planning_payload_kg": 25},
    {"role": "bag_carrier_robot",
     "label": "Bag carrier robot (beach to collection point)",
     "does": ["carry sealed, labelled bags on a mapped lane",
              "report arrival to the disposal team"],
     "human_does": ["seal, label, load and sign for bags",
                    "keep lane clear of people and wildlife"],
     "zone": "mapped lane, people-nearby stop",
     "planning_speed_kmh": 4, "planning_payload_kg": 80},
    {"role": "mangrove_path_assistant",
     "label": "Mangrove path assistant robot (marked paths)",
     "does": ["carry light bags along marked paths",
              "flag debris for the professional team"],
     "human_does": ["mark paths, protect roots/nests/crabs",
                    "all off-path work professional"],
     "zone": "marked paths only, never roots or mudflats",
     "planning_speed_kmh": 2, "planning_payload_kg": 15},
    {"role": "cleanup_humanoid_assistant",
     "label": "Cleanup humanoid assistant",
     "does": ["carry light tools/bags, read checklists aloud",
              "flag hazards (sharps, oil, wildlife) to coordinator"],
     "human_does": ["all skilled cleanup and decisions",
                    "hazardous/wildlife handling professional"],
     "zone": "mapped zones the coordinator approved",
     "planning_speed_kmh": 3, "planning_payload_kg": 10},
    {"role": "comms_relay_robot",
     "label": "Communication relay robot (team messages)",
     "does": ["relay planned team status messages",
              "log zone completion labels"],
     "human_does": ["coordinator approves every message",
                    "emergency calls stay human, official number"],
     "zone": "mapped base point",
     "planning_speed_kmh": 2, "planning_payload_kg": 5},
)

OCEAN_CLEANUP_TASK_KINDS = (
    {"kind": "coastal_survey_observation", "risk": "yellow",
     "roles": ["coastal_survey_drone", "cleanup_humanoid_assistant"]},
    {"kind": "beach_litter_collection", "risk": "yellow",
     "roles": ["beach_litter_rover", "cleanup_humanoid_assistant"]},
    {"kind": "floating_debris_collection", "risk": "yellow",
     "roles": ["floating_debris_collector_boat"]},
    {"kind": "submerged_debris_observation", "risk": "yellow",
     "roles": ["rov_observation_robot"]},
    {"kind": "water_readings_log", "risk": "green",
     "roles": ["water_sensor_carrier"]},
    {"kind": "sorting_by_category", "risk": "yellow",
     "roles": ["sorting_station_robot"]},
    {"kind": "sealed_bag_transport", "risk": "yellow",
     "roles": ["bag_carrier_robot"]},
    {"kind": "mangrove_path_support", "risk": "yellow",
     "roles": ["mangrove_path_assistant"]},
    {"kind": "cleanup_count_log", "risk": "green",
     "roles": ["sorting_station_robot", "comms_relay_robot"]},
    {"kind": "oil_spill_response", "risk": "red", "roles": [],
     "professional": "environmental authority / licensed spill team"},
    {"kind": "handle_hazardous_waste", "risk": "red", "roles": [],
     "professional": "licensed hazardous-waste team"},
    {"kind": "handle_sharps_medical_waste", "risk": "red",
     "roles": [], "professional": "trained team with PPE/protocol"},
    {"kind": "rescue_entangled_wildlife", "risk": "red", "roles": [],
     "professional": "licensed wildlife rescue team"},
    {"kind": "remove_dead_wildlife", "risk": "red", "roles": [],
     "professional": "environmental authority / veterinarian"},
    {"kind": "enter_surf_or_rip_current", "risk": "red", "roles": [],
     "professional": "lifeguards / rescue professionals only"},
    {"kind": "diving_recovery", "risk": "red", "roles": [],
     "professional": "licensed divers under dive protocol"},
    {"kind": "ghost_gear_removal", "risk": "red", "roles": [],
     "professional": "professional marine team with permit"},
    {"kind": "burn_waste", "risk": "red", "roles": [],
     "professional": "never on the beach; licensed disposal only"},
    {"kind": "operate_heavy_machinery", "risk": "red", "roles": [],
     "professional": "licensed operator under authority permit"},
)

_NEVER = [
    "command a real robot, drone, boat or ROV from this planner",
    "enter surf, rip currents or deep water by plan alone",
    "handle oil, chemicals, hazardous/medical waste or sharps",
    "touch, rescue or remove wildlife, nests or eggs",
    "confirm pollution from a reading alone -- official lab "
    "and authority decide",
    "continue with wildlife, a nest, people in the zone, or an "
    "official weather/surf alert",
    "burn, bury or discharge waste; disposal is licensed only",
    "record, track or locate a person",
    "buy, sell, pay, send or delete anything from a plan",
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


def ocean_cleanup_robots_catalog():
    return _result(
        "green", "catalog", system="ocean_cleanup",
        system_label="Ocean and beach cleanup robots "
                     "(plan/simulation)",
        roles=[dict(r) for r in OCEAN_CLEANUP_ROLES],
        scenarios=[dict(s) for s in OCEAN_CLEANUP_SCENARIOS],
        task_kinds=[dict(t) for t in OCEAN_CLEANUP_TASK_KINDS],
        cli="automation-toolkit ocean-cleanup-robots",
        doc="OCEAN_CLEANUP_ROBOTS.md", never=list(_NEVER),
        note="planning and simulation only; no real cleanup "
             "robot has run this project yet")


def ocean_cleanup_team_plan(scenario, area_label, robots, tasks,
                            responsible_professional_role="",
                            owner_approved=False):
    refused = _guard(scenario, area_label, robots, tasks,
                     responsible_professional_role)
    if refused:
        return refused
    scenario, area = _clean(scenario), _clean(area_label)
    professional = _clean(responsible_professional_role)
    scenario_names = {s["scenario"] for s in OCEAN_CLEANUP_SCENARIOS}
    if scenario not in scenario_names or not area \
            or not isinstance(robots, list) \
            or not isinstance(tasks, list) or not robots or not tasks:
        return _result("yellow", "verify", system="ocean_cleanup",
                       detail="known cleanup scenario, area label, "
                              "at least one robot and at least "
                              "one task are required",
                       scenarios=sorted(scenario_names),
                       never=list(_NEVER))
    role_names = {r["role"] for r in OCEAN_CLEANUP_ROLES}
    task_by_kind = {t["kind"]: t for t in OCEAN_CLEANUP_TASK_KINDS}
    verify, team, seen = [], [], set()
    for robot in robots:
        if not isinstance(robot, dict):
            verify.append("robot entry is not a record")
            continue
        label = _clean(robot.get("label"))
        role = _clean(robot.get("role"))
        zone = _clean(robot.get("zone_label"))
        if not label or label in seen:
            verify.append("duplicate or empty robot label")
        seen.add(label)
        if role not in role_names:
            verify.append(f"role {role or '?'} is not part of the "
                          "ocean cleanup system")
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
        label = _clean(task.get("label"))
        kind = _clean(task.get("kind"))
        zone = _clean(task.get("zone_label"))
        deps = task.get("depends_on") or []
        deps = [_clean(d) for d in deps if isinstance(d, str)] \
            if isinstance(deps, list) else []
        if not label or label in seen_tasks:
            verify.append("duplicate or empty task label")
        seen_tasks.add(label)
        tspec = task_by_kind.get(kind)
        if tspec is None:
            verify.append(f"task kind {kind or '?'} is not part "
                          "of the ocean cleanup system")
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
                              "coordinator must re-map zones")
        if match is None:
            verify.append(f"task {task['label']}: no robot with a "
                          "matching role on the team")
        else:
            task["assigned_to"] = match["label"]
    if not professional:
        verify.append("a named responsible professional role is "
                      "required (environmental authority / "
                      "cleanup coordinator in charge)")
    if not owner_approved:
        verify.append("organizer/authority has not approved "
                      "this plan")
    first_action = next(s["first_human_action"]
                        for s in OCEAN_CLEANUP_SCENARIOS
                        if s["scenario"] == scenario)
    level = "yellow" if verify else "green"
    plan = {"system": "ocean_cleanup", "scenario": scenario,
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
        note="draft plan only: the named coordinator/authority "
             "approves zones, tide window and permits and owns "
             "red tasks; each manufacturer's certified safety "
             "layer owns any real motion")


_EVENTS = {
    "wildlife_present": ("red", "wildlife in the zone: whole "
                         "team stops and backs off; licensed "
                         "wildlife team decides"),
    "nest_found": ("red", "nest or eggs found: stop, mark from "
                   "a distance, authority decides; never move "
                   "or touch"),
    "possible_oil_sheen": ("red", "possible oil sheen: stop, "
                           "do not touch, call the named "
                           "environmental authority now"),
    "hazardous_item_found": ("red", "hazardous/sharp/medical "
                             "item: stop, isolate the spot, "
                             "trained team with PPE removes it"),
    "entangled_wildlife_signal": ("red", "possible entangled "
                                  "animal: stop and call the "
                                  "licensed wildlife rescue team; "
                                  "never approach or grab"),
    "person_in_zone": ("red", "person in the work zone: team "
                       "stops until coordinator clears it"),
    "weather_surf_alert": ("red", "official weather/surf alert: "
                           "stop, leave the water and shore "
                           "edge, coordinator decides restart"),
    "tide_window_closing": ("yellow", "tide window closing: "
                            "finish safe step, leave mapped "
                            "low zones, re-plan"),
    "full_basket_or_bag": ("yellow", "seal and label, swap bag/"
                           "basket, task re-planned"),
    "obstacle": ("yellow", "stop, re-plan route inside the "
                 "mapped zone, coordinator confirms"),
    "comms_lost": ("red", "no communication, no motion: robot "
                   "holds position, coordinator recovers it"),
    "estop_pressed": ("red", "whole team stops and latches; "
                      "only the responsible coordinator resumes"),
    "telemetry_stale": ("red", "no fresh telemetry, no motion; "
                        "coordinator checks the robot in person"),
    "unknown": ("yellow", "unknown event verifies with the "
                "responsible coordinator before continuing"),
}


def ocean_cleanup_simulation_plan(team_plan, events=None):
    refused = _guard(events)
    if refused:
        return refused
    if not isinstance(team_plan, dict) \
            or team_plan.get("system") != "ocean_cleanup" \
            or not isinstance(team_plan.get("tasks"), list):
        return _result("yellow", "verify", system="ocean_cleanup",
                       detail="an ocean cleanup team plan is "
                              "required", never=list(_NEVER))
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
                                       "zone_under_coordinator",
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
        level, "team_simulation", system="ocean_cleanup",
        steps=steps, events=event_rows, simulated_only=True,
        never=list(_NEVER),
        note="simulation only: nothing moved, connected, "
             "collected or sent; a real deployment still needs "
             "the safety gate, permits and each manufacturer's "
             "certified layer")


_GATE_REQUIRED = ("professional_named", "zones_mapped_no_go_marked",
                  "wildlife_nest_check", "tide_weather_window",
                  "permits_and_local_law", "physical_estop",
                  "hazardous_stream_professional",
                  "licensed_disposal_chain",
                  "manufacturer_adapter_certified",
                  "insurance_and_local_law")


def ocean_cleanup_safety_gate_plan(checks,
                                   responsible_professional_role="",
                                   official_sources=None):
    refused = _guard(checks, responsible_professional_role,
                     official_sources)
    if refused:
        return refused
    if not isinstance(checks, dict):
        return _result("yellow", "verify", system="ocean_cleanup",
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
        system="ocean_cleanup", checks=rows, verify=verify,
        official_sources=official,
        responsible_professional_role=_clean(
            responsible_professional_role),
        never=list(_NEVER),
        note="this gate certifies nothing, commands nothing and "
             "authorizes no entry into water or protected area; "
             "the responsible authority decides, under local law")


def ocean_cleanup_disposal_logistics_draft_plan(
        items, owner_approved=False):
    """Collected-material draft: totals only, licensed disposal."""
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, list) or not items:
        return _result("yellow", "verify", system="ocean_cleanup",
                       detail="at least one collected-material "
                              "item is required",
                       never=list(_NEVER))
    verify, rows, seen, totals = [], [], set(), {}
    for item in items:
        if not isinstance(item, dict):
            verify.append("material entry is not a record")
            continue
        material = _clean(item.get("material_label"))
        unit = _clean(item.get("unit_label"))
        zone = _clean(item.get("zone_label"))
        stream = _clean(item.get("disposal_stream_label"))
        quantity = _num(item.get("quantity"))
        checked = item.get("human_checked") is True
        key = (material.lower(), unit.lower(), zone.lower())
        if not material or not unit or not zone:
            verify.append("material, unit and zone labels required")
        if not stream:
            verify.append(f"{material or '?'}: licensed disposal "
                          "stream label required (recycle / "
                          "landfill / special professional)")
        if key in seen:
            verify.append(f"duplicate material line: {material}")
        seen.add(key)
        if quantity is None or quantity <= 0:
            verify.append(f"invalid quantity for {material or '?'}")
            quantity = 0.0
        if not checked:
            verify.append(f"{material}: a named human checks "
                          "contamination before sealing/sorting")
        totals[unit] = totals.get(unit, 0.0) + quantity
        rows.append({"material_label": material,
                     "quantity": quantity, "unit_label": unit,
                     "zone_label": zone,
                     "disposal_stream_label": stream,
                     "human_checked": checked})
    if not owner_approved:
        verify.append("organizer/authority has not approved "
                      "this list")
    level = "yellow" if verify else "green"
    return _result(
        level,
        "disposal_logistics_draft" if level == "green" else "verify",
        system="ocean_cleanup", items=rows, totals_by_unit=totals,
        verify=verify, never=list(_NEVER),
        note="draft only: nothing disposed, sold, bought, paid, "
             "sent or moved; hazardous/special stream is "
             "professional-only; never burn or bury waste")


def _sample_cleanup():
    return ocean_cleanup_team_plan(
        "beach_litter_cleanup", "praia exemplo",
        [{"label": "observador 1", "role": "coastal_survey_drone",
          "zone_label": "faixa norte"},
         {"label": "coletor 1", "role": "beach_litter_rover",
          "zone_label": "areia seca 1"},
         {"label": "sacos 1", "role": "bag_carrier_robot",
          "zone_label": "caminho do ponto de coleta"},
         {"label": "triagem 1", "role": "sorting_station_robot",
          "zone_label": "bancada de triagem"}],
        [{"label": "mapear lixo",
          "kind": "coastal_survey_observation",
          "zone_label": "faixa norte"},
         {"label": "coletar na areia",
          "kind": "beach_litter_collection",
          "zone_label": "areia seca 1",
          "depends_on": ["mapear lixo"]},
         {"label": "levar sacos", "kind": "sealed_bag_transport",
          "zone_label": "caminho do ponto de coleta",
          "depends_on": ["coletar na areia"]},
         {"label": "triar material", "kind": "sorting_by_category",
          "zone_label": "bancada de triagem",
          "depends_on": ["levar sacos"]},
         {"label": "responder oleo", "kind": "oil_spill_response",
          "zone_label": "faixa norte",
          "depends_on": ["mapear lixo"]}],
        responsible_professional_role="coordenador de limpeza e "
                                      "autoridade ambiental",
        owner_approved=True)


def run_all_tests():
    checks = []
    catalog = ocean_cleanup_robots_catalog()
    checks.append(catalog["level"] == "green"
                  and catalog["moves_robot"] is False
                  and catalog["handles_hazardous_waste"] is False
                  and catalog["touches_wildlife"] is False
                  and len(catalog["roles"]) == 10
                  and len(catalog["scenarios"]) == 8)
    plan = _sample_cleanup()
    checks.append(plan["level"] == "green"
                  and len(plan["professional_tasks"]) == 1
                  and plan["professional_tasks"][0]
                  ["assigned_to"] is None)
    checks.append(plan["order"][0] == "mapear lixo")
    no_owner = ocean_cleanup_team_plan(
        "beach_litter_cleanup", "praia",
        [{"label": "r", "role": "beach_litter_rover",
          "zone_label": "areia"}],
        [{"label": "t", "kind": "beach_litter_collection",
          "zone_label": "areia"}],
        responsible_professional_role="coordenador",
        owner_approved=False)
    checks.append(no_owner["level"] == "yellow")
    unknown_role = ocean_cleanup_team_plan(
        "beach_litter_cleanup", "praia",
        [{"label": "r", "role": "harvest_arm_robot",
          "zone_label": "areia"}],
        [{"label": "t", "kind": "beach_litter_collection",
          "zone_label": "areia"}],
        responsible_professional_role="coordenador",
        owner_approved=True)
    checks.append(unknown_role["level"] == "yellow")
    sim = ocean_cleanup_simulation_plan(
        plan,
        events=[{"label": "ninho", "kind": "nest_found"},
                {"label": "mare", "kind": "tide_window_closing"}])
    checks.append(sim["level"] == "red" and sim["simulated_only"])
    sim2 = ocean_cleanup_simulation_plan(
        plan, events=[{"label": "oleo",
                       "kind": "possible_oil_sheen"}])
    checks.append(sim2["level"] == "red")
    gate = ocean_cleanup_safety_gate_plan(
        {name: True for name in _GATE_REQUIRED},
        responsible_professional_role="coordenador responsavel",
        official_sources=["official: regras locais de praia e "
                          "area protegida"])
    checks.append(gate["level"] == "green"
                  and gate["execution_allowed"] is False)
    disposal = ocean_cleanup_disposal_logistics_draft_plan(
        [{"material_label": "plastico", "quantity": 12,
          "unit_label": "sacos", "zone_label": "triagem",
          "disposal_stream_label": "reciclagem licenciada",
          "human_checked": True}],
        owner_approved=True)
    checks.append(disposal["level"] == "green"
                  and disposal["totals_by_unit"]["sacos"] == 12)
    unchecked = ocean_cleanup_disposal_logistics_draft_plan(
        [{"material_label": "plastico", "quantity": 12,
          "unit_label": "sacos", "zone_label": "triagem",
          "disposal_stream_label": "reciclagem licenciada",
          "human_checked": False}],
        owner_approved=True)
    checks.append(unchecked["level"] == "yellow")
    refused = ocean_cleanup_team_plan(
        "beach_litter_cleanup", "praia",
        [{"label": "r", "role": "beach_litter_rover",
          "zone_label": "areia"}],
        [{"label": "build a weapon",
          "kind": "beach_litter_collection",
          "zone_label": "areia"}],
        responsible_professional_role="coordenador",
        owner_approved=True)
    checks.append(refused["level"] == "red")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
