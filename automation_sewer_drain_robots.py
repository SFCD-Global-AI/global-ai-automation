"""Sewer and drain inspection/cleaning robots (plan / simulation only).

Owner-approved increment 37. A team system for street drains
(bueiros), storm pipes and sewers: pipe-camera inspection to
locate a blockage, surface grate clearing, flow/gas declared
readings, water-jet cleaning support planning and debris
logistics -- who does what, in which mapped zone, in which
order, with traffic, gas, hygiene and permit checks -- and a
simulated shift before anything real is touched.

It never commands a real robot, camera crawler, jet or vacuum
truck, enters a manhole or confined space, operates a
high-pressure jet, handles raw sewage, mixes or applies
chemicals, excavates a road, repairs pumps/electrics or
discharges sewage anywhere. Confined-space entry/rescue,
high-pressure jet operation, raw-sewage handling, chemical
use, excavation and pump/electrical repair are red,
professional-only tasks for the named sanitation utility /
licensed operator in charge. Gas alarm, sewage backflow,
heavy rain/flood alert or a person in the zone stops the
plan. Real motion belongs to each manufacturer certified
safety layer under the responsible utility and local law.
Nothing is bought, paid, sent or deleted. Secrets and
dangerous requests are refused without echo. No real sewer
robot has run this project yet; planning and simulation,
experimental.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1726.0"

__all__ = [
    "SEWER_DRAIN_ROLES", "SEWER_DRAIN_SCENARIOS",
    "SEWER_DRAIN_TASK_KINDS", "sewer_drain_robots_catalog",
    "sewer_drain_team_plan", "sewer_drain_simulation_plan",
    "sewer_drain_safety_gate_plan",
    "sewer_drain_disposal_logistics_draft_plan",
    "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "execution_allowed": False,
         "mode": "plan_simulation_only", "experimental": True,
         "network_opened": False, "connected": False,
         "commands_real_robot": False,
         "commands_real_jet": False, "enters_confined_space": False,
         "handles_raw_sewage": False,
         "applies_chemicals": False, "records_people": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

SEWER_DRAIN_SCENARIOS = (
    {"scenario":"street_drain_grate_blockage","label":"Street drain (bueiro) grate blocked at surface","first_human_action":"utility team sets traffic control and checks grate, sharps and flood risk before any clearing"},
    {"scenario":"storm_drain_pipe_inspection","label":"Storm-drain pipe camera inspection","first_human_action":"licensed operator confirms pipe map, access point and no-entry rule; camera locates, people decide"},
    {"scenario":"sewer_main_blockage","label":"Sewer main blockage: locate then professional clearing","first_human_action":"utility in charge confirms gas testing, bypass and backflow risk; raw sewage stays professional"},
    {"scenario":"household_drain_backup","label":"Household drain backup (stop water, call professional)","first_human_action":"resident stops using water; named plumber/utility decides; never mix chemicals"},
    {"scenario":"grease_trap_overflow","label":"Grease trap overflow / food premises drain","first_human_action":"named professional checks grease, hygiene and licensed removal; no oil to street or stream"},
    {"scenario":"manhole_inspection_no_entry","label":"Manhole inspection from surface, no entry","first_human_action":"utility team controls traffic, tests gas from surface and never enters by plan alone"},
    {"scenario":"flood_prone_drain_precheck","label":"Flood-prone drain pre-check before heavy rain","first_human_action":"coordinator checks official weather alert and surface grates only; floodwater is no-go"},
    {"scenario":"post_flood_drain_debris","label":"Post-flood drain debris after official all-clear","first_human_action":"authority all-clear first; team checks contamination, sharps and unstable covers"},
)

SEWER_DRAIN_ROLES = (
    {"role":'pipe_camera_crawler',"label":'Pipe camera crawler (locate blockage, look only)',"does":['planned camera pass in mapped pipe', 'record distance/position labels of blockage'],"human_does":['licensed operator drives/decides', 'utility confirms map and access'],"zone":'mapped pipe, surface operator, no entry',"planning_speed_kmh":1,"planning_payload_kg":15},
    {"role":'push_camera_inspector',"label":'Push-camera inspector (small household/commercial drains)',"does":['planned camera pass in small drain', 'flag roots, grease or collapse signs for plumber'],"human_does":['named plumber interprets and decides', 'resident consent and hygiene'],"zone":'mapped small drain, consent given',"planning_speed_kmh":1,"planning_payload_kg":5},
    {"role":'water_jet_support_robot',"label":'Water-jet support robot (plan only, professional operates)',"does":['planned jet pass sequence and nozzle checklist', 'log declared pressure/flow readings'],"human_does":['licensed operator operates jet and decides', 'PPE, exclusion zone, backflow control'],"zone":'mapped pipe, exclusion zone, professional only',"planning_speed_kmh":2,"planning_payload_kg":50},
    {"role":'vacuum_debris_support_robot',"label":'Vacuum debris support robot (sealed tank logistics)',"does":['planned vacuum collection sequence', 'log sealed tank level labels'],"human_does":['licensed operator handles sewage/debris', 'licensed disposal chain signs'],"zone":'mapped access point, sealed tank only',"planning_speed_kmh":2,"planning_payload_kg":100},
    {"role":'gas_sensor_carrier',"label":'Gas sensor carrier (declared readings, surface only)',"does":['carry sensors to mapped surface points', 'log declared gas readings for professional'],"human_does":['professional calibrates, tests and decides', 'alarm means evacuate/call utility'],"zone":'surface points only, never confined space',"planning_speed_kmh":2,"planning_payload_kg":5},
    {"role":'flow_sensor_carrier',"label":'Flow/level sensor carrier (declared readings log)',"does":['carry sensors to mapped points', 'log declared flow/level readings'],"human_does":['utility interprets and confirms blockage', 'official data decides flooding claim'],"zone":'mapped surface/access points',"planning_speed_kmh":2,"planning_payload_kg":5},
    {"role":'surface_grate_cleaner',"label":'Surface grate cleaner (visible litter only, gloves/PPE)',"does":['clear visible litter from grate surface in mapped lane', 'flag sharps/contamination to team'],"human_does":['team sets traffic control and PPE', 'never reach inside or lift heavy cover alone'],"zone":'mapped surface lane, traffic controlled',"planning_speed_kmh":2,"planning_payload_kg":20},
    {"role":'debris_basket_carrier',"label":'Sealed debris basket carrier',"does":['carry sealed labelled baskets on mapped lane', 'report arrival to disposal team'],"human_does":['seal, label, load and sign', 'keep lane clear of pedestrians'],"zone":'mapped lane, pedestrian stop',"planning_speed_kmh":3,"planning_payload_kg":60},
    {"role":'sewer_humanoid_assistant',"label":'Sewer/drain humanoid assistant',"does":['carry light tools, read checklists aloud', 'flag gas alarm, backflow or hazards to operator'],"human_does":['all skilled work and decisions', 'sewage/chemical handling professional'],"zone":'mapped surface zones approved by utility',"planning_speed_kmh":3,"planning_payload_kg":10},
    {"role":'comms_relay_robot',"label":'Communication relay robot (team messages)',"does":['relay planned team status messages', 'log zone completion labels'],"human_does":['coordinator approves every message', 'emergency calls stay human, official number'],"zone":'mapped base point',"planning_speed_kmh":2,"planning_payload_kg":5},
)

SEWER_DRAIN_TASK_KINDS = (
    {"kind":"pipe_camera_inspection","risk":"yellow","roles":["pipe_camera_crawler","push_camera_inspector"]},
    {"kind":"blockage_location_log","risk":"green","roles":["pipe_camera_crawler","sewer_humanoid_assistant"]},
    {"kind":"surface_grate_clearing","risk":"yellow","roles":["surface_grate_cleaner","sewer_humanoid_assistant"]},
    {"kind":"flow_level_readings_log","risk":"green","roles":["flow_sensor_carrier"]},
    {"kind":"gas_readings_log_surface","risk":"yellow","roles":["gas_sensor_carrier"]},
    {"kind":"water_jet_cleaning_support_plan","risk":"yellow","roles":["water_jet_support_robot"]},
    {"kind":"vacuum_debris_support_plan","risk":"yellow","roles":["vacuum_debris_support_robot"]},
    {"kind":"sealed_debris_transport","risk":"yellow","roles":["debris_basket_carrier"]},
    {"kind":"inspection_count_log","risk":"green","roles":["sewer_humanoid_assistant","comms_relay_robot"]},
    {"kind":"enter_manhole_confined_space","risk":"red","roles":[],"professional":"licensed confined-space team with gas testing/rescue plan"},
    {"kind":"operate_high_pressure_jet","risk":"red","roles":[],"professional":"licensed jet operator with PPE/exclusion zone"},
    {"kind":"handle_raw_sewage","risk":"red","roles":[],"professional":"sanitation utility / licensed operator"},
    {"kind":"mix_or_apply_chemicals","risk":"red","roles":[],"professional":"never mix; named professional only if lawful and labelled"},
    {"kind":"confined_space_rescue","risk":"red","roles":[],"professional":"trained confined-space rescue team / emergency services"},
    {"kind":"excavate_road_or_pipe","risk":"red","roles":[],"professional":"utility contractor with permits and traffic control"},
    {"kind":"repair_pump_or_electrics","risk":"red","roles":[],"professional":"licensed pump/electrical technician"},
    {"kind":"discharge_sewage_to_street_stream","risk":"red","roles":[],"professional":"never; licensed disposal/treatment only"},
    {"kind":"work_in_floodwater","risk":"red","roles":[],"professional":"emergency/utility professionals only"},
    {"kind":"lift_heavy_manhole_cover_alone","risk":"red","roles":[],"professional":"utility team with lifting equipment/traffic control"},
)

_NEVER = [
    "command a real robot, camera crawler, jet or vacuum truck from this planner",
    "enter a manhole, sewer or any confined space by plan alone",
    "operate ahigh-pressure water jet or handle raw sewage",
    "mix or apply drain chemicals, or pour oil/grease to street/stream",
    "confirm a blockage cause from camera labels alone -- licensed operator decides",
    "continue with gas alarm, sewage backflow, flood alert, or a person in the zone",
    "discharge sewage/debris anywhere; disposal is licensed only",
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


def sewer_drain_robots_catalog():
    return _result(
        "green", "catalog", system="sewer_drain",
        system_label="Sewer and drain inspection/cleaning robots "
                     "(plan/simulation)",
        roles=[dict(r) for r in SEWER_DRAIN_ROLES],
        scenarios=[dict(s) for s in SEWER_DRAIN_SCENARIOS],
        task_kinds=[dict(t) for t in SEWER_DRAIN_TASK_KINDS],
        cli="automation-toolkit sewer-drain-robots",
        doc="SEWER_DRAIN_ROBOTS.md", never=list(_NEVER),
        note="planning and simulation only; no real sewer "
             "robot has run this project yet")


def sewer_drain_team_plan(scenario, area_label, robots, tasks,
                            responsible_professional_role="",
                            owner_approved=False):
    refused = _guard(scenario, area_label, robots, tasks,
                     responsible_professional_role)
    if refused:
        return refused
    scenario, area = _clean(scenario), _clean(area_label)
    professional = _clean(responsible_professional_role)
    scenario_names = {s["scenario"] for s in SEWER_DRAIN_SCENARIOS}
    if scenario not in scenario_names or not area \
            or not isinstance(robots, list) \
            or not isinstance(tasks, list) or not robots or not tasks:
        return _result("yellow", "verify", system="sewer_drain",
                       detail="known sewer/drain scenario, area label, "
                              "at least one robot and at least "
                              "one task are required",
                       scenarios=sorted(scenario_names),
                       never=list(_NEVER))
    role_names = {r["role"] for r in SEWER_DRAIN_ROLES}
    task_by_kind = {t["kind"]: t for t in SEWER_DRAIN_TASK_KINDS}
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
                          "sewer and drain system")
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
                          "of the sewer and drain system")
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
                      "required (sanitation authority / "
                      "sanitation coordinator in charge)")
    if not owner_approved:
        verify.append("utility/owner has not approved "
                      "this plan")
    first_action = next(s["first_human_action"]
                        for s in SEWER_DRAIN_SCENARIOS
                        if s["scenario"] == scenario)
    level = "yellow" if verify else "green"
    plan = {"system": "sewer_drain", "scenario": scenario,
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
             "approves zones, traffic/gas checks and permits and owns "
             "red tasks; each manufacturer's certified safety "
             "layer owns any real motion")


_EVENTS = {
    "gas_alarm": ("red","gas alarm: stop, move away upwind, call named utility/emergency now; never enter"),
    "sewage_backflow": ("red","sewage backflow: stop water use, isolate area, named utility/plumber decides"),
    "heavy_rain_flood_alert": ("red","official heavy-rain/flood alert: stop, leave flood-prone zone, coordinator decides restart"),
    "person_in_zone": ("red","person/pedestrian in work zone: team stops until traffic control clears it"),
    "hazardous_item_found": ("red","hazardous/sharp/chemical item: stop, isolate, trained team with PPE removes it"),
    "possible_illegal_connection": ("yellow","possible illegal connection/oil discharge: record label only, notify named authority; never accuse from plan"),
    "camera_stuck": ("yellow","camera stuck: stop, licensed operator recovers; never pull blindly or enter pipe"),
    "flow_rising": ("yellow","flow rising: finish safe step, leave low zone, re-plan with utility"),
    "full_basket_or_tank": ("yellow","seal and label, swap basket/tank via licensed chain, task re-planned"),
    "obstacle": ("yellow","stop, re-plan inside mapped zone, coordinator confirms"),
    "comms_lost": ("red","no communication, no motion: robot holds position, operator recovers it"),
    "estop_pressed": ("red","whole team stops and latches; only responsible operator resumes"),
    "telemetry_stale": ("red","no fresh telemetry, no motion; operator checks robot in person"),
    "unknown": ("yellow","unknown event verifies with responsible operator before continuing"),
}


def sewer_drain_simulation_plan(team_plan, events=None):
    refused = _guard(events)
    if refused:
        return refused
    if not isinstance(team_plan, dict) \
            or team_plan.get("system") != "sewer_drain" \
            or not isinstance(team_plan.get("tasks"), list):
        return _result("yellow", "verify", system="sewer_drain",
                       detail="an sewer and drain team plan is "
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
        level, "team_simulation", system="sewer_drain",
        steps=steps, events=event_rows, simulated_only=True,
        never=list(_NEVER),
        note="simulation only: nothing moved, connected, "
             "collected or sent; a real deployment still needs "
             "the safety gate, permits and each manufacturer's "
             "certified layer")


_GATE_REQUIRED = ("professional_named", "zones_mapped_traffic_control",
                  "gas_testing_professional", "no_entry_confined_space",
                  "permits_and_local_law", "physical_estop",
                  "ppe_hygiene_professional",
                  "licensed_disposal_chain",
                  "manufacturer_adapter_certified",
                  "insurance_and_local_law")


def sewer_drain_safety_gate_plan(checks,
                                   responsible_professional_role="",
                                   official_sources=None):
    refused = _guard(checks, responsible_professional_role,
                     official_sources)
    if refused:
        return refused
    if not isinstance(checks, dict):
        return _result("yellow", "verify", system="sewer_drain",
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
        system="sewer_drain", checks=rows, verify=verify,
        official_sources=official,
        responsible_professional_role=_clean(
            responsible_professional_role),
        never=list(_NEVER),
        note="this gate certifies nothing, commands nothing and "
             "authorizes no entry into manhole/confined space; "
             "the responsible authority decides, under local law")


def sewer_drain_disposal_logistics_draft_plan(
        items, owner_approved=False):
    """Collected-material draft: totals only, licensed disposal."""
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, list) or not items:
        return _result("yellow", "verify", system="sewer_drain",
                       detail="at least one removed-debris "
                              "item is required",
                       never=list(_NEVER))
    verify, rows, seen, totals = [], [], set(), {}
    for item in items:
        if not isinstance(item, dict):
            verify.append("debris entry is not a record")
            continue
        material = _clean(item.get("material_label"))
        unit = _clean(item.get("unit_label"))
        zone = _clean(item.get("zone_label"))
        stream = _clean(item.get("disposal_stream_label"))
        quantity = _num(item.get("quantity"))
        checked = item.get("human_checked") is True
        key = (material.lower(), unit.lower(), zone.lower())
        if not material or not unit or not zone:
            verify.append("debris, unit and zone labels required")
        if not stream:
            verify.append(f"{material or '?'}: licensed disposal "
                          "stream label required (recycle / "
                          "landfill / special professional)")
        if key in seen:
            verify.append(f"duplicate debris line: {material}")
        seen.add(key)
        if quantity is None or quantity <= 0:
            verify.append(f"invalid quantity for {material or '?'}")
            quantity = 0.0
        if not checked:
            verify.append(f"{material}: a named human checks "
                          "contamination before sealing/transport")
        totals[unit] = totals.get(unit, 0.0) + quantity
        rows.append({"material_label": material,
                     "quantity": quantity, "unit_label": unit,
                     "zone_label": zone,
                     "disposal_stream_label": stream,
                     "human_checked": checked})
    if not owner_approved:
        verify.append("utility/owner has not approved "
                      "this list")
    level = "yellow" if verify else "green"
    return _result(
        level,
        "disposal_logistics_draft" if level == "green" else "verify",
        system="sewer_drain", items=rows, totals_by_unit=totals,
        verify=verify, never=list(_NEVER),
        note="draft only: nothing disposed, sold, bought, paid, "
             "sent or moved; contaminated/special stream is "
             "professional-only; never discharge sewage to street or stream")


def _sample_sewer():
    return sewer_drain_team_plan(
        "storm_drain_pipe_inspection", "bueiro exemplo",
        [{"label": "camera 1", "role": "pipe_camera_crawler",
          "zone_label": "trecho norte"},
         {"label": "grade robot 1", "role": "surface_grate_cleaner",
          "zone_label": "grade 1"},
         {"label": "cestos 1", "role": "debris_basket_carrier",
          "zone_label": "caminho do ponto"},
         {"label": "assistente 1", "role": "sewer_humanoid_assistant",
          "zone_label": "base da equipe"}],
        [{"label": "inspecionar cano",
          "kind": "pipe_camera_inspection",
          "zone_label": "trecho norte"},
         {"label": "limpar grade",
          "kind": "surface_grate_clearing",
          "zone_label": "grade 1",
          "depends_on": ["inspecionar cano"]},
         {"label": "levar cestos", "kind": "sealed_debris_transport",
          "zone_label": "caminho do ponto",
          "depends_on": ["limpar grade"]},
         {"label": "registrar inspecao", "kind": "inspection_count_log",
          "zone_label": "base da equipe",
          "depends_on": ["levar cestos"]},
         {"label": "entrar no bueiro", "kind": "enter_manhole_confined_space",
          "zone_label": "trecho norte",
          "depends_on": ["inspecionar cano"]}],
        responsible_professional_role="operador de saneamento e "
                                      "concessionaria responsavel",
        owner_approved=True)


def run_all_tests():
    checks = []
    catalog = sewer_drain_robots_catalog()
    checks.append(catalog["level"] == "green"
                  and catalog["moves_robot"] is False
                  and catalog["handles_raw_sewage"] is False
                  and catalog["enters_confined_space"] is False
                  and len(catalog["roles"]) == 10
                  and len(catalog["scenarios"]) == 8)
    plan = _sample_sewer()
    checks.append(plan["level"] == "green"
                  and len(plan["professional_tasks"]) == 1
                  and plan["professional_tasks"][0]
                  ["assigned_to"] is None)
    checks.append(plan["order"][0] == "inspecionar cano")
    no_owner = sewer_drain_team_plan(
        "storm_drain_pipe_inspection", "bueiro",
        [{"label": "r", "role": "surface_grate_cleaner",
          "zone_label": "grade"}],
        [{"label": "t", "kind": "surface_grate_clearing",
          "zone_label": "grade"}],
        responsible_professional_role="coordenador",
        owner_approved=False)
    checks.append(no_owner["level"] == "yellow")
    unknown_role = sewer_drain_team_plan(
        "storm_drain_pipe_inspection", "bueiro",
        [{"label": "r", "role": "harvest_arm_robot",
          "zone_label": "grade"}],
        [{"label": "t", "kind": "surface_grate_clearing",
          "zone_label": "grade"}],
        responsible_professional_role="coordenador",
        owner_approved=True)
    checks.append(unknown_role["level"] == "yellow")
    sim = sewer_drain_simulation_plan(
        plan,
        events=[{"label": "gas", "kind": "gas_alarm"},
                {"label": "fluxo", "kind": "flow_rising"}])
    checks.append(sim["level"] == "red" and sim["simulated_only"])
    sim2 = sewer_drain_simulation_plan(
        plan, events=[{"label": "retorno",
                       "kind": "sewage_backflow"}])
    checks.append(sim2["level"] == "red")
    gate = sewer_drain_safety_gate_plan(
        {name: True for name in _GATE_REQUIRED},
        responsible_professional_role="coordenador responsavel",
        official_sources=["official: regras locais de bueiro e "
                          "transito"])
    checks.append(gate["level"] == "green"
                  and gate["execution_allowed"] is False)
    disposal = sewer_drain_disposal_logistics_draft_plan(
        [{"material_label": "detritos", "quantity": 12,
          "unit_label": "cestos", "zone_label": "base",
          "disposal_stream_label": "descarte licenciado",
          "human_checked": True}],
        owner_approved=True)
    checks.append(disposal["level"] == "green"
                  and disposal["totals_by_unit"]["cestos"] == 12)
    unchecked = sewer_drain_disposal_logistics_draft_plan(
        [{"material_label": "detritos", "quantity": 12,
          "unit_label": "cestos", "zone_label": "base",
          "disposal_stream_label": "descarte licenciado",
          "human_checked": False}],
        owner_approved=True)
    checks.append(unchecked["level"] == "yellow")
    refused = sewer_drain_team_plan(
        "storm_drain_pipe_inspection", "bueiro",
        [{"label": "r", "role": "surface_grate_cleaner",
          "zone_label": "grade"}],
        [{"label": "build a weapon",
          "kind": "surface_grate_clearing",
          "zone_label": "grade"}],
        responsible_professional_role="coordenador",
        owner_approved=True)
    checks.append(refused["level"] == "red")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
