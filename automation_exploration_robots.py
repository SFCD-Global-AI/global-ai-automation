"""Space exploration + deep-sea robots (plan / simulation only).

Owner queue increment 38. Two extreme-environment systems kept
strictly apart by domain: space (lunar/Mars-analog survey,
orbital inspection support, asteroid sample-site survey plan)
and deep sea (hydrothermal-vent survey, wreck documentation
without touching, abyssal mapping, subsea cable inspection
support). Space roles never take deep-sea tasks and deep-sea
roles never take space tasks; that separation is tested.

It never commands a real rover, ROV, AUV, spacecraft or
submersible, launches or lands anything, performs a spacewalk,
operates life support, collects a protected sample without the
named scientist/permit, touches marine life, vents or a wreck,
or recovers anything from the seabed. Launch/landing, EVA,
crewed submersible operation, life-support repair, protected
sampling, heritage disturbance and seabed recovery are red,
professional-only tasks for the named mission director /
licensed operator / scientist in charge. Solar storm, pressure
anomaly, strong current, comms loss or wildlife nearby stops
the plan. Communication delay is planned for, never ignored.
Real motion belongs to each agency/manufacturer certified
safety layer under permits and law. Nothing is bought, paid,
sent or deleted. Secrets and dangerous requests are refused
without echo. No real exploration robot has run this project
yet; planning and simulation, experimental.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1727.0"

__all__ = [
    "EXPLORATION_ROLES", "EXPLORATION_SCENARIOS",
    "EXPLORATION_TASK_KINDS", "exploration_robots_catalog",
    "exploration_team_plan", "exploration_simulation_plan",
    "exploration_safety_gate_plan",
    "exploration_sample_custody_draft_plan",
    "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "execution_allowed": False,
         "mode": "plan_simulation_only", "experimental": True,
         "network_opened": False, "connected": False,
         "commands_real_robot": False,
         "commands_real_spacecraft": False,
         "commands_real_submersible": False,
         "collects_protected_sample": False,
         "touches_marine_life_or_wreck": False, "records_people": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

EXPLORATION_SCENARIOS = (
    {"scenario":"lunar_surface_survey","domain":"space","label":"Lunar surface survey (mapped traverse, photo/sensor log)","first_human_action":"mission director confirms traverse map, comms delay, abort points and planetary-protection rules"},
    {"scenario":"mars_analog_field_test","domain":"space","label":"Mars-analog field test on Earth (desert/volcanic site)","first_human_action":"named scientist confirms site permit, wildlife/heritage check and simulated delay rules"},
    {"scenario":"orbital_inspection_support","domain":"space","label":"Orbital station/satellite inspection support (look only)","first_human_action":"flight director confirms keep-out zones; inspection never touches or grapples by plan alone"},
    {"scenario":"asteroid_sample_site_survey","domain":"space","label":"Asteroid sample-site survey plan (scientist decides sampling)","first_human_action":"principal scientist confirms sample permit and contamination controls before any collection plan"},
    {"scenario":"deep_sea_vent_survey","domain":"deep_sea","label":"Hydrothermal vent survey (observe, never touch fauna)","first_human_action":"chief scientist confirms marine permit, no-touch distances and current limits"},
    {"scenario":"deep_sea_wreck_documentation","domain":"deep_sea","label":"Wreck documentation (photo map only, heritage protected)","first_human_action":"heritage authority confirms no-touch/no-recovery rule; documentation only"},
    {"scenario":"abyssal_plain_mapping","domain":"deep_sea","label":"Abyssal plain mapping (sonar/sensor survey lines)","first_human_action":"expedition leader confirms survey box, protected-area check and recovery plan"},
    {"scenario":"subsea_cable_inspection","domain":"deep_sea","label":"Subsea cable inspection support (look and log only)","first_human_action":"cable owner/licensed operator confirms route, exclusion zone and repair authority"},
)

EXPLORATION_ROLES = (
    {"role":'planetary_rover',"domain":"space","label":'Planetary rover (mapped traverse, look/log only)',"does":['planned traverse in mapped zone','photo and sensor reading log'],"human_does":['mission director approves traverse and abort points','scientist interprets readings'],"zone":'mapped traverse, comms-delay aware',"planning_speed_kmh":1,"planning_payload_kg":50},
    {"role":'sample_arm_robot',"domain":"space","label":'Sample arm robot (sealed containers, scientist decides)',"does":['planned sealed-container handling sequence','label and chain-of-custody log'],"human_does":['principal scientist decides any sampling','contamination control and permit'],"zone":'approved sample site only',"planning_speed_kmh":1,"planning_payload_kg":10},
    {"role":'orbital_inspection_robot',"domain":"space","label":'Orbital inspection robot (look only, keep-out zones)',"does":['planned inspection pass outside keep-out zone','photo log for flight team'],"human_does":['flight director owns approach decisions','never grapple/repair by plan alone'],"zone":'outside keep-out zone',"planning_speed_kmh":1,"planning_payload_kg":5},
    {"role":'habitat_humanoid_assistant',"domain":"space","label":'Habitat humanoid assistant (checklists, light logistics)',"does":['read checklists aloud, carry light sealed items','flag alarms to crew/mission control'],"human_does":['crew owns life support and all repairs','medical decisions stay human'],"zone":'approved habitat zones',"planning_speed_kmh":2,"planning_payload_kg":10},
    {"role":'deep_sea_rov',"domain":"deep_sea","label":'Deep-sea ROV (tethered, look/log only)',"does":['planned survey lines in mapped box','photo/sensor log, no-touch distances'],"human_does":['licensed pilot operates and decides','chief scientist owns sampling decisions'],"zone":'mapped survey box, current limits',"planning_speed_kmh":2,"planning_payload_kg":20},
    {"role":'deep_sea_auv',"domain":"deep_sea","label":'Deep-sea AUV (autonomous survey lines, plan only)',"does":['planned sonar/sensor survey lines','declared readings log'],"human_does":['expedition leader approves box and recovery','protected-area check'],"zone":'mapped survey box',"planning_speed_kmh":4,"planning_payload_kg":10},
    {"role":'seafloor_sensor_carrier',"domain":"deep_sea","label":'Seafloor sensor carrier (place/recover plan, licensed team)',"does":['planned sensor placement sequence','position and reading labels log'],"human_does":['licensed team deploys/recovers','scientist interprets data'],"zone":'approved seafloor points',"planning_speed_kmh":2,"planning_payload_kg":30},
    {"role":'sealed_sample_carrier',"domain":"both","label":'Sealed sample/data carrier (chain of custody)',"does":['carry sealed labelled containers on mapped lane','report arrival to science team'],"human_does":['seal, label, sign custody','contamination check'],"zone":'mapped lane, custody handover points',"planning_speed_kmh":2,"planning_payload_kg":20},
    {"role":'exploration_humanoid_assistant',"domain":"both","label":'Exploration humanoid assistant (mission support)',"does":['carry light tools, read checklists aloud','flag hazards to mission director'],"human_does":['all skilled work and decisions','sampling/heritage decisions professional'],"zone":'approved base/habitat zones',"planning_speed_kmh":3,"planning_payload_kg":10},
    {"role":'comms_relay_robot',"domain":"both","label":'Communication relay robot (delay-aware team messages)',"does":['relay planned status messages with delay labels','log zone completion labels'],"human_does":['mission director approves every message','emergency calls stay human, official channel'],"zone":'mapped base point',"planning_speed_kmh":2,"planning_payload_kg":5},
)

EXPLORATION_TASK_KINDS = (
    {"kind":"surface_survey_log","risk":"yellow","domain":"space","roles":["planetary_rover"]},
    {"kind":"sealed_sample_handling_plan","risk":"yellow","domain":"space","roles":["sample_arm_robot","sealed_sample_carrier"]},
    {"kind":"orbital_inspection_log","risk":"yellow","domain":"space","roles":["orbital_inspection_robot"]},
    {"kind":"habitat_checklist_support","risk":"green","domain":"space","roles":["habitat_humanoid_assistant","exploration_humanoid_assistant"]},
    {"kind":"deep_sea_survey_log","risk":"yellow","domain":"deep_sea","roles":["deep_sea_rov","deep_sea_auv"]},
    {"kind":"wreck_photo_documentation","risk":"yellow","domain":"deep_sea","roles":["deep_sea_rov"]},
    {"kind":"seafloor_sensor_log","risk":"yellow","domain":"deep_sea","roles":["seafloor_sensor_carrier","deep_sea_auv"]},
    {"kind":"cable_inspection_log","risk":"yellow","domain":"deep_sea","roles":["deep_sea_rov","deep_sea_auv"]},
    {"kind":"sealed_sample_transport","risk":"yellow","domain":"both","roles":["sealed_sample_carrier"]},
    {"kind":"mission_count_log","risk":"green","domain":"both","roles":["exploration_humanoid_assistant","comms_relay_robot"]},
    {"kind":"launch_or_land_spacecraft","risk":"red","domain":"space","roles":[],"professional":"space agency / licensed launch operator and flight director"},
    {"kind":"eva_spacewalk","risk":"red","domain":"space","roles":[],"professional":"trained astronaut crew and flight director only"},
    {"kind":"repair_life_support","risk":"red","domain":"space","roles":[],"professional":"crew/flight engineers; life support is never a plan-only task"},
    {"kind":"collect_protected_sample","risk":"red","domain":"both","roles":[],"professional":"principal scientist with permit and contamination control"},
    {"kind":"operate_crewed_submersible","risk":"red","domain":"deep_sea","roles":[],"professional":"licensed submersible pilot and expedition leader"},
    {"kind":"touch_marine_life_or_vent","risk":"red","domain":"deep_sea","roles":[],"professional":"never touch; chief scientist decides any permitted sampling"},
    {"kind":"disturb_or_recover_wreck","risk":"red","domain":"deep_sea","roles":[],"professional":"heritage authority; documentation only unless lawfully permitted"},
    {"kind":"seabed_recovery_or_salvage","risk":"red","domain":"deep_sea","roles":[],"professional":"licensed salvage/expedition team with permits"},
    {"kind":"command_real_rover_rov_spacecraft","risk":"red","domain":"both","roles":[],"professional":"agency/manufacturer certified layer under mission director"},
)

_NEVER = [
    "command a real rover, ROV, AUV, spacecraft or submersible from this planner",
    "launch, land, grapple, dock or perform a spacewalk by plan alone",
    "operate or repair life support, or make medical decisions for crew",
    "collect a protected sample without named scientist and permit",
    "touch marine life, hydrothermal vents, coral or a wreck",
    "recover or salvage anything from the seabed by plan alone",
    "continue through solar storm, pressure anomaly, strong current or comms loss",
    "ignore communication delay or abort points in a traverse plan",
    "mix space and deep-sea roles/tasks: domains stay strictly apart",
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


def exploration_robots_catalog():
    return _result(
        "green", "catalog", system="exploration",
        system_label="Space + deep-sea exploration inspection/cleaning robots "
                     "(plan/simulation)",
        roles=[dict(r) for r in EXPLORATION_ROLES],
        scenarios=[dict(s) for s in EXPLORATION_SCENARIOS],
        task_kinds=[dict(t) for t in EXPLORATION_TASK_KINDS],
        cli="automation-toolkit exploration-robots",
        doc="EXPLORATION_ROBOTS.md", never=list(_NEVER),
        note="planning and simulation only; no real exploration "
             "robot has run this project yet")


def exploration_team_plan(scenario, area_label, robots, tasks,
                            responsible_professional_role="",
                            owner_approved=False):
    refused = _guard(scenario, area_label, robots, tasks,
                     responsible_professional_role)
    if refused:
        return refused
    scenario, area = _clean(scenario), _clean(area_label)
    professional = _clean(responsible_professional_role)
    scenario_names = {s["scenario"] for s in EXPLORATION_SCENARIOS}
    if scenario not in scenario_names or not area \
            or not isinstance(robots, list) \
            or not isinstance(tasks, list) or not robots or not tasks:
        return _result("yellow", "verify", system="exploration",
                       detail="known space/deep-sea scenario, area label, "
                              "at least one robot and at least "
                              "one task are required",
                       scenarios=sorted(scenario_names),
                       never=list(_NEVER))
    role_names = {r["role"] for r in EXPLORATION_ROLES}
    task_by_kind = {t["kind"]: t for t in EXPLORATION_TASK_KINDS}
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
                          "space + deep-sea exploration system")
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
                          "of the space + deep-sea exploration system")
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
    scenario_domain = next(s["domain"] for s in EXPLORATION_SCENARIOS
                           if s["scenario"] == scenario)
    role_domain = {r["role"]: r["domain"] for r in EXPLORATION_ROLES}
    for member in team:
        dom = role_domain.get(member["role"])
        if dom and dom != "both" and dom != scenario_domain:
            verify.append(f"robot {member['label']}: {dom} role in a "
                          f"{scenario_domain} scenario; space and "
                          "deep-sea domains stay strictly apart")
    for task in task_rows:
        spec = task_by_kind.get(task["kind"])
        if spec and spec["domain"] != "both" \
                and spec["domain"] != scenario_domain:
            verify.append(f"task {task['label']}: {spec['domain']} "
                          f"task in a {scenario_domain} scenario; "
                          "domains stay strictly apart")
    if not professional:
        verify.append("a named responsible professional role is "
                      "required (mission director / "
                      "expedition leader in charge)")
    if not owner_approved:
        verify.append("mission owner has not approved "
                      "this plan")
    first_action = next(s["first_human_action"]
                        for s in EXPLORATION_SCENARIOS
                        if s["scenario"] == scenario)
    level = "yellow" if verify else "green"
    plan = {"system": "exploration", "scenario": scenario,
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
        note="draft plan only: the named mission director "
             "approves zones, abort points and permits and owns "
             "red tasks; each manufacturer's certified safety "
             "layer owns any real motion")


_EVENTS = {
    "solar_storm_alert": ("red","solar storm alert: stop exposed work, crew/mission director decides shelter and restart"),
    "pressure_anomaly": ("red","pressure anomaly: stop, move to safe state, licensed operator/crew decides; never improvise"),
    "current_too_strong": ("red","current beyond limit: stop survey, recover vehicle by licensed team plan"),
    "wildlife_nearby": ("red","marine life nearby: stop, increase distance, chief scientist decides; never touch or chase"),
    "comms_delay_exceeded": ("yellow","delay beyond plan: hold position, use pre-agreed abort/wait rules, mission director decides"),
    "dust_storm": ("yellow","dust storm: finish safe step, protect optics/panels per checklist, re-plan traverse"),
    "sample_contamination_risk": ("yellow","contamination risk: seal and label, scientist decides; sample never opened by plan"),
    "battery_low": ("yellow","return to charge point by mapped lane, task re-planned"),
    "obstacle": ("yellow","stop, re-plan inside mapped zone, mission director confirms"),
    "comms_lost": ("red","no communication, no motion: vehicle holds safe state, operator recovers it"),
    "estop_pressed": ("red","whole team stops and latches; only responsible operator resumes"),
    "telemetry_stale": ("red","no fresh telemetry, no motion; operator checks vehicle state"),
    "unknown": ("yellow","unknown event verifies with mission director before continuing"),
}


def exploration_simulation_plan(team_plan, events=None):
    refused = _guard(events)
    if refused:
        return refused
    if not isinstance(team_plan, dict) \
            or team_plan.get("system") != "exploration" \
            or not isinstance(team_plan.get("tasks"), list):
        return _result("yellow", "verify", system="exploration",
                       detail="an exploration team plan is "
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
                                       "zone_under_mission_director",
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
        level, "team_simulation", system="exploration",
        steps=steps, events=event_rows, simulated_only=True,
        never=list(_NEVER),
        note="simulation only: nothing moved, connected, "
             "collected or sent; a real deployment still needs "
             "the safety gate, permits and each manufacturer's "
             "certified layer")


_GATE_REQUIRED = ("mission_director_named", "zones_mapped_abort_points",
                  "permits_and_local_law", "planetary_protection",
                  "marine_heritage_protection", "comms_delay_plan",
                  "physical_estop", "no_touch_wildlife_wreck",
                  "manufacturer_adapter_certified",
                  "insurance_and_local_law")


def exploration_safety_gate_plan(checks,
                                   responsible_professional_role="",
                                   official_sources=None):
    refused = _guard(checks, responsible_professional_role,
                     official_sources)
    if refused:
        return refused
    if not isinstance(checks, dict):
        return _result("yellow", "verify", system="exploration",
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
        system="exploration", checks=rows, verify=verify,
        official_sources=official,
        responsible_professional_role=_clean(
            responsible_professional_role),
        never=list(_NEVER),
        note="this gate certifies nothing, commands nothing and "
             "authorizes no launch, EVA, sampling or recovery; "
             "the mission director decides, under permits/law")


def exploration_sample_custody_draft_plan(
        items, owner_approved=False):
    """Sealed sample/data custody draft: totals only, signed chain."""
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, list) or not items:
        return _result("yellow", "verify", system="exploration",
                       detail="at least one sealed-sample "
                              "item is required",
                       never=list(_NEVER))
    verify, rows, seen, totals = [], [], set(), {}
    for item in items:
        if not isinstance(item, dict):
            verify.append("sample entry is not a record")
            continue
        material = _clean(item.get("material_label"))
        unit = _clean(item.get("unit_label"))
        zone = _clean(item.get("zone_label"))
        stream = _clean(item.get("custody_stream_label"))
        quantity = _num(item.get("quantity"))
        checked = item.get("human_checked") is True
        key = (material.lower(), unit.lower(), zone.lower())
        if not material or not unit or not zone:
            verify.append("sample, unit and zone labels required")
        if not stream:
            verify.append(f"{material or '?'}: sealed custody "
                          "stream label required (recycle / "
                          "landfill / special professional)")
        if key in seen:
            verify.append(f"duplicate sample line: {material}")
        seen.add(key)
        if quantity is None or quantity <= 0:
            verify.append(f"invalid quantity for {material or '?'}")
            quantity = 0.0
        if not checked:
            verify.append(f"{material}: a named human checks "
                          "contamination/custody before sealing/transport")
        totals[unit] = totals.get(unit, 0.0) + quantity
        rows.append({"material_label": material,
                     "quantity": quantity, "unit_label": unit,
                     "zone_label": zone,
                     "custody_stream_label": stream,
                     "human_checked": checked})
    if not owner_approved:
        verify.append("mission owner has not approved "
                      "this list")
    level = "yellow" if verify else "green"
    return _result(
        level,
        "sample_custody_draft" if level == "green" else "verify",
        system="exploration", items=rows, totals_by_unit=totals,
        verify=verify, never=list(_NEVER),
        note="draft only: nothing opened, sold, bought, paid, "
             "sent or moved; protected samples stay sealed "
             "under named scientist custody")


def _sample_exploration():
    return exploration_team_plan(
        "lunar_surface_survey", "cratera exemplo",
        [{"label": "rover 1", "role": "planetary_rover",
          "zone_label": "travessia norte"},
         {"label": "amostras 1", "role": "sealed_sample_carrier",
          "zone_label": "caminho do modulo"},
         {"label": "assistente 1",
          "role": "exploration_humanoid_assistant",
          "zone_label": "base da missao"}],
        [{"label": "mapear superficie",
          "kind": "surface_survey_log",
          "zone_label": "travessia norte"},
         {"label": "levar amostras lacradas",
          "kind": "sealed_sample_transport",
          "zone_label": "caminho do modulo",
          "depends_on": ["mapear superficie"]},
         {"label": "registrar missao", "kind": "mission_count_log",
          "zone_label": "base da missao",
          "depends_on": ["levar amostras lacradas"]},
         {"label": "pousar nave", "kind": "launch_or_land_spacecraft",
          "zone_label": "travessia norte",
          "depends_on": ["mapear superficie"]}],
        responsible_professional_role="diretor de missao e "
                                      "cientista responsavel",
        owner_approved=True)


def run_all_tests():
    checks = []
    catalog = exploration_robots_catalog()
    checks.append(catalog["level"] == "green"
                  and catalog["moves_robot"] is False
                  and catalog["commands_real_spacecraft"] is False
                  and catalog["commands_real_submersible"] is False
                  and catalog["touches_marine_life_or_wreck"] is False
                  and len(catalog["roles"]) == 10
                  and len(catalog["scenarios"]) == 8)
    domains = {s["domain"] for s in EXPLORATION_SCENARIOS}
    checks.append(domains == {"space", "deep_sea"})
    plan = _sample_exploration()
    checks.append(plan["level"] == "green"
                  and len(plan["professional_tasks"]) == 1
                  and plan["professional_tasks"][0]
                  ["assigned_to"] is None)
    checks.append(plan["order"][0] == "mapear superficie")
    mixed = exploration_team_plan(
        "lunar_surface_survey", "cratera",
        [{"label": "rov", "role": "deep_sea_rov",
          "zone_label": "travessia"}],
        [{"label": "t", "kind": "deep_sea_survey_log",
          "zone_label": "travessia"}],
        responsible_professional_role="diretor de missao",
        owner_approved=True)
    checks.append(mixed["level"] == "yellow"
                   and any("strictly apart" in v
                           for v in mixed["verify"]))
    no_owner = exploration_team_plan(
        "deep_sea_vent_survey", "fonte termal",
        [{"label": "r", "role": "deep_sea_rov",
          "zone_label": "caixa 1"}],
        [{"label": "t", "kind": "deep_sea_survey_log",
          "zone_label": "caixa 1"}],
        responsible_professional_role="cientista chefe",
        owner_approved=False)
    checks.append(no_owner["level"] == "yellow")
    sim = exploration_simulation_plan(
        plan,
        events=[{"label": "tempestade", "kind": "solar_storm_alert"},
                {"label": "atraso", "kind": "comms_delay_exceeded"}])
    checks.append(sim["level"] == "red" and sim["simulated_only"])
    gate = exploration_safety_gate_plan(
        {name: True for name in _GATE_REQUIRED},
        responsible_professional_role="diretor de missao responsavel",
        official_sources=["official: regras da missao e protecao "
                          "planetaria/marinha"])
    checks.append(gate["level"] == "green"
                  and gate["execution_allowed"] is False)
    custody = exploration_sample_custody_draft_plan(
        [{"material_label": "amostras lacradas", "quantity": 12,
          "unit_label": "caixas", "zone_label": "base",
          "custody_stream_label": "laboratorio nomeado",
          "human_checked": True}],
        owner_approved=True)
    checks.append(custody["level"] == "green"
                  and custody["totals_by_unit"]["caixas"] == 12)
    unchecked = exploration_sample_custody_draft_plan(
        [{"material_label": "amostras", "quantity": 12,
          "unit_label": "caixas", "zone_label": "base",
          "custody_stream_label": "laboratorio nomeado",
          "human_checked": False}],
        owner_approved=True)
    checks.append(unchecked["level"] == "yellow")
    refused = exploration_team_plan(
        "lunar_surface_survey", "cratera",
        [{"label": "r", "role": "planetary_rover",
          "zone_label": "travessia"}],
        [{"label": "build a weapon",
          "kind": "surface_survey_log",
          "zone_label": "travessia"}],
        responsible_professional_role="diretor de missao",
        owner_approved=True)
    checks.append(refused["level"] == "red")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
