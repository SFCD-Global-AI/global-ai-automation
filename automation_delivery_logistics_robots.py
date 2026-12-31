"""Delivery + logistics robots (plan / simulation only).

Owner queue increment 40. Two systems kept strictly apart by
domain: warehouse logistics (picking support, returns sorting,
cold-chain packing, parcel-locker loading) and last-mile
delivery (mapped sidewalk delivery, rural drone delivery
support with licensed pilot, grocery handover, sealed pharmacy
delivery). The named operations manager is always in charge;
robots only plan, carry sealed parcels, sort by label and log
counts. Parcels are never opened by a plan.

It never commands a real robot, drone or vehicle, drives on a
public road, flies a drone, operates a forklift, opens or
inspects a parcel, enters a customer home, decides controlled
medicine delivery, carries hazardous goods, or chases a thief.
Public-road driving, unlicensed drone flight, forklift/heavy
machinery operation, parcel opening, home entry, controlled
medicine decisions and hazardous-goods carriage are red,
professional-only tasks for the named operations manager /
licensed driver/pilot / pharmacist in charge. A pedestrian
close by, leaking/damaged parcel, severe weather, temperature
excursion or theft attempt stops the plan. Sidewalk access for
wheelchairs and emergency routes is never blocked by a plan.
Real motion belongs to each manufacturer certified safety
layer under permits and local law. Nothing is bought, paid,
sent or deleted. Secrets and dangerous requests are refused
without echo. No real delivery robot has run this project
yet; planning and simulation, experimental.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1729.0"

__all__ = [
    "DELIVERY_LOGISTICS_ROLES", "DELIVERY_LOGISTICS_SCENARIOS",
    "DELIVERY_LOGISTICS_TASK_KINDS", "delivery_logistics_robots_catalog",
    "delivery_logistics_team_plan", "delivery_logistics_simulation_plan",
    "delivery_logistics_safety_gate_plan",
    "delivery_logistics_parcel_logistics_draft_plan",
    "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "execution_allowed": False,
         "mode": "plan_simulation_only", "experimental": True,
         "network_opened": False, "connected": False,
         "commands_real_robot": False,
         "opens_parcels": False,
         "drives_public_road": False,
         "flies_drone": False,
         "enters_customer_home": False, "records_people": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

DELIVERY_LOGISTICS_SCENARIOS = (
    {"scenario":"warehouse_picking_support","domain":"warehouse","label":"Warehouse picking support (mapped aisles, sealed totes)","first_human_action":"operations manager confirms aisle map, pedestrian zones and tote sealing"},
    {"scenario":"returns_sorting_center","domain":"warehouse","label":"Returns sorting center (label sort, damage flag)","first_human_action":"manager confirms sorting rules; damaged/leaking parcels isolated by trained staff"},
    {"scenario":"cold_chain_packing","domain":"warehouse","label":"Cold-chain packing (temperature log, sealed boxes)","first_human_action":"named checker confirms temperature range and sealed packing before dispatch plan"},
    {"scenario":"parcel_locker_loading","domain":"warehouse","label":"Parcel locker loading (labelled compartments)","first_human_action":"manager confirms locker map and customer privacy; codes stay human/system-issued"},
    {"scenario":"sidewalk_delivery_mapped","domain":"last_mile","label":"Sidewalk delivery on mapped route (pedestrian first)","first_human_action":"operations manager confirms route, crossings and wheelchair/emergency access never blocked"},
    {"scenario":"rural_drone_delivery_support","domain":"last_mile","label":"Rural drone delivery support (licensed pilot decides flight)","first_human_action":"licensed pilot confirms permit, weather, drop zone and no-fly areas"},
    {"scenario":"grocery_delivery_handover","domain":"last_mile","label":"Grocery delivery handover at door (never enter home)","first_human_action":"coordinator confirms handover point and cold items first; resident receives at door"},
    {"scenario":"pharmacy_sealed_delivery","domain":"last_mile","label":"Sealed pharmacy delivery (pharmacist decides)","first_human_action":"pharmacist confirms sealed package, recipient check and controlled-medicine rules"},
)

DELIVERY_LOGISTICS_ROLES = (
    {"role":'picking_support_robot',"domain":"warehouse","label":'Picking support robot (sealed totes, mapped aisles)',"does":['planned pick sequence by label', 'tote count log'],"human_does":['staff pick/check items', 'manager owns exceptions'],"zone":'mapped warehouse aisles',"planning_speed_kmh":3,"planning_payload_kg":30},
    {"role":'inventory_shelf_robot',"domain":"warehouse","label":'Inventory shelf robot (count labels only)',"does":['planned shelf count pass', 'mismatch flag log'],"human_does":['staff verify mismatches', 'never open parcels'],"zone":'mapped shelf aisles',"planning_speed_kmh":2,"planning_payload_kg":10},
    {"role":'returns_sorter_robot',"domain":"warehouse","label":'Returns sorter robot (label sort, damage flag)',"does":['planned sorting sequence', 'flag damaged/leaking parcels'],"human_does":['trained staff handle damaged items', 'refund decisions human'],"zone":'returns zone',"planning_speed_kmh":3,"planning_payload_kg":20},
    {"role":'cold_chain_packer_robot',"domain":"warehouse","label":'Cold-chain packer robot (sealed boxes, temp log)',"does":['planned packing sequence', 'declared temperature log'],"human_does":['named checker confirms range', 'food/medicine safety decisions'],"zone":'cold packing zone',"planning_speed_kmh":2,"planning_payload_kg":20},
    {"role":'sidewalk_delivery_robot',"domain":"last_mile","label":'Sidewalk delivery robot (mapped route, pedestrian first)',"does":['planned route with crossings', 'stop/yield points log'],"human_does":['operator supervises route', 'never block wheelchair/emergency access'],"zone":'mapped sidewalk route',"planning_speed_kmh":5,"planning_payload_kg":30},
    {"role":'delivery_drone_support_robot',"domain":"last_mile","label":'Delivery drone support robot (plan only, licensed pilot)',"does":['planned drop-zone checklist', 'weather/permit log'],"human_does":['licensed pilot flies and decides', 'no-fly and privacy rules'],"zone":'approved drop zone only',"planning_speed_kmh":1,"planning_payload_kg":5},
    {"role":'handover_humanoid_assistant',"domain":"last_mile","label":'Handover humanoid assistant (doorstep, never enter)',"does":['carry sealed bags to door point', 'handover checklist aloud'],"human_does":['resident receives at door', 'identity/medicine checks human'],"zone":'doorstep handover point',"planning_speed_kmh":3,"planning_payload_kg":15},
    {"role":'sealed_parcel_carrier',"domain":"both","label":'Sealed parcel carrier (labelled, never opens)',"does":['carry sealed labelled parcels on mapped lane', 'report arrival'],"human_does":['seal, label, sign', 'keep lane clear'],"zone":'mapped lane',"planning_speed_kmh":4,"planning_payload_kg":40},
    {"role":'route_planner_assistant',"domain":"both","label":'Route planner assistant (sequence draft)',"does":['draft stop sequence', 'time-window flags'],"human_does":['manager approves route', 'driver/pilot decisions human'],"zone":'base planning point',"planning_speed_kmh":1,"planning_payload_kg":5},
    {"role":'comms_relay_robot',"domain":"both","label":'Communication relay robot (team messages)',"does":['relay planned status messages', 'log zone completion labels'],"human_does":['manager approves messages', 'emergency calls stay human'],"zone":'mapped base point',"planning_speed_kmh":2,"planning_payload_kg":5},
)

DELIVERY_LOGISTICS_TASK_KINDS = (
    {"kind":"picking_sequence_support","risk":"yellow","domain":"warehouse","roles":['picking_support_robot']},
    {"kind":"inventory_count_log","risk":"green","domain":"warehouse","roles":['inventory_shelf_robot']},
    {"kind":"returns_label_sorting","risk":"yellow","domain":"warehouse","roles":['returns_sorter_robot']},
    {"kind":"cold_chain_packing_sequence","risk":"yellow","domain":"warehouse","roles":['cold_chain_packer_robot']},
    {"kind":"sidewalk_route_delivery_plan","risk":"yellow","domain":"last_mile","roles":['sidewalk_delivery_robot']},
    {"kind":"drone_drop_support_plan","risk":"yellow","domain":"last_mile","roles":['delivery_drone_support_robot']},
    {"kind":"doorstep_handover_support","risk":"yellow","domain":"last_mile","roles":['handover_humanoid_assistant']},
    {"kind":"sealed_parcel_transport","risk":"yellow","domain":"both","roles":['sealed_parcel_carrier']},
    {"kind":"route_sequence_draft","risk":"green","domain":"both","roles":['route_planner_assistant', 'comms_relay_robot']},
    {"kind":"count_log","risk":"green","domain":"both","roles":['inventory_shelf_robot', 'route_planner_assistant', 'comms_relay_robot']},
    {"kind":"drive_vehicle_public_road","risk":"red","domain":"last_mile","roles":[],"professional":"licensed driver; road driving is never a plan-only task"},
    {"kind":"fly_drone_delivery","risk":"red","domain":"last_mile","roles":[],"professional":"licensed drone pilot with permit and weather check"},
    {"kind":"open_or_inspect_parcel","risk":"red","domain":"both","roles":[],"professional":"never by plan; lawful inspection by authorized staff only"},
    {"kind":"enter_customer_home","risk":"red","domain":"last_mile","roles":[],"professional":"never; handover at door point only"},
    {"kind":"operate_forklift_heavy_machinery","risk":"red","domain":"warehouse","roles":[],"professional":"licensed forklift/heavy machinery operator"},
    {"kind":"controlled_medicine_decision","risk":"red","domain":"last_mile","roles":[],"professional":"pharmacist in charge"},
    {"kind":"carry_hazardous_goods","risk":"red","domain":"both","roles":[],"professional":"licensed dangerous-goods carrier with declarations"},
    {"kind":"chase_or_confront_thief","risk":"red","domain":"last_mile","roles":[],"professional":"never chase; operator calls police/emergency"},
    {"kind":"block_access_route","risk":"red","domain":"last_mile","roles":[],"professional":"never block wheelchair, emergency or fire access"},
)

_NEVER = [
    "command a real robot, drone or vehicle from this planner",
    "drive on a public road or fly a drone by plan alone",
    "open, inspect or photograph inside a parcel",
    "enter a customer home; handover at the door point only",
    "operate a forklift or heavy machinery",
    "decide controlled-medicine delivery; pharmacist decides",
    "carry hazardous goods without licensed carrier/declarations",
    "chase or confront a thief; operator calls police",
    "block wheelchair, emergency or fire access routes",
    "mix warehouse and last-mile roles/tasks: domains stay strictly apart",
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


def delivery_logistics_robots_catalog():
    return _result(
        "green", "catalog", system="delivery_logistics",
        system_label="Space + deep-sea delivery_logistics inspection/cleaning robots "
                     "(plan/simulation)",
        roles=[dict(r) for r in DELIVERY_LOGISTICS_ROLES],
        scenarios=[dict(s) for s in DELIVERY_LOGISTICS_SCENARIOS],
        task_kinds=[dict(t) for t in DELIVERY_LOGISTICS_TASK_KINDS],
        cli="automation-toolkit delivery_logistics-robots",
        doc="DELIVERY_LOGISTICS_ROBOTS.md", never=list(_NEVER),
        note="planning and simulation only; no real delivery_logistics "
             "robot has run this project yet")


def delivery_logistics_team_plan(scenario, area_label, robots, tasks,
                            responsible_professional_role="",
                            owner_approved=False):
    refused = _guard(scenario, area_label, robots, tasks,
                     responsible_professional_role)
    if refused:
        return refused
    scenario, area = _clean(scenario), _clean(area_label)
    professional = _clean(responsible_professional_role)
    scenario_names = {s["scenario"] for s in DELIVERY_LOGISTICS_SCENARIOS}
    if scenario not in scenario_names or not area \
            or not isinstance(robots, list) \
            or not isinstance(tasks, list) or not robots or not tasks:
        return _result("yellow", "verify", system="delivery_logistics",
                       detail="known warehouse/last-mile scenario, area label, "
                              "at least one robot and at least "
                              "one task are required",
                       scenarios=sorted(scenario_names),
                       never=list(_NEVER))
    role_names = {r["role"] for r in DELIVERY_LOGISTICS_ROLES}
    task_by_kind = {t["kind"]: t for t in DELIVERY_LOGISTICS_TASK_KINDS}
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
                          "delivery + logistics system")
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
                          "of the delivery + logistics system")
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
                              "operations manager must re-map zones")
        if match is None:
            verify.append(f"task {task['label']}: no robot with a "
                          "matching role on the team")
        else:
            task["assigned_to"] = match["label"]
    scenario_domain = next(s["domain"] for s in DELIVERY_LOGISTICS_SCENARIOS
                           if s["scenario"] == scenario)
    role_domain = {r["role"]: r["domain"] for r in DELIVERY_LOGISTICS_ROLES}
    for member in team:
        dom = role_domain.get(member["role"])
        if dom and dom != "both" and dom != scenario_domain:
            verify.append(f"robot {member['label']}: {dom} role in a "
                          f"{scenario_domain} scenario; warehouse and "
                          "last-mile domains stay strictly apart")
    for task in task_rows:
        spec = task_by_kind.get(task["kind"])
        if spec and spec["domain"] != "both" \
                and spec["domain"] != scenario_domain:
            verify.append(f"task {task['label']}: {spec['domain']} "
                          f"task in a {scenario_domain} scenario; "
                          "domains stay strictly apart")
    if not professional:
        verify.append("a named responsible professional role is "
                      "required (operations manager / "
                      "licensed lead in charge)")
    if not owner_approved:
        verify.append("operations owner has not approved "
                      "this plan")
    first_action = next(s["first_human_action"]
                        for s in DELIVERY_LOGISTICS_SCENARIOS
                        if s["scenario"] == scenario)
    level = "yellow" if verify else "green"
    plan = {"system": "delivery_logistics", "scenario": scenario,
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
        note="draft plan only: the named operations manager "
             "approves routes, pedestrian checks and permits and owns "
             "red tasks; each manufacturer's certified safety "
             "layer owns any real motion")


_EVENTS = {
    "pedestrian_close": ("red","pedestrian close: stop and yield, operator confirms clear route"),
    "parcel_leaking_damaged": ("red","leaking/damaged parcel: stop, isolate, trained staff handle it"),
    "severe_weather": ("red","severe weather: stop route/flight plan, manager/pilot decides restart"),
    "temperature_excursion": ("red","cold-chain temperature out of range: stop, named checker decides; never deliver by plan"),
    "theft_attempt": ("red","theft attempt: stop, do not chase/confront, operator calls police"),
    "address_mismatch": ("yellow","address/label mismatch: hold parcel sealed, manager verifies"),
    "battery_low": ("yellow","return to charge point by mapped lane, task re-planned"),
    "full_locker_or_tote": ("yellow","seal and label, swap via named human, task re-planned"),
    "obstacle": ("yellow","stop, re-plan inside mapped zone, manager confirms"),
    "comms_lost": ("red","no communication, no motion: robot holds position, operator recovers it"),
    "estop_pressed": ("red","whole team stops and latches; only responsible operator resumes"),
    "telemetry_stale": ("red","no fresh telemetry, no motion; operator checks robot in person"),
    "unknown": ("yellow","unknown event verifies with operations manager before continuing"),
}


def delivery_logistics_simulation_plan(team_plan, events=None):
    refused = _guard(events)
    if refused:
        return refused
    if not isinstance(team_plan, dict) \
            or team_plan.get("system") != "delivery_logistics" \
            or not isinstance(team_plan.get("tasks"), list):
        return _result("yellow", "verify", system="delivery_logistics",
                       detail="an delivery_logistics team plan is "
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
                                       "zone_under_operations_manager",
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
        level, "team_simulation", system="delivery_logistics",
        steps=steps, events=event_rows, simulated_only=True,
        never=list(_NEVER),
        note="simulation only: nothing moved, connected, "
             "collected or sent; a real deployment still needs "
             "the safety gate, permits and each manufacturer's "
             "certified layer")


_GATE_REQUIRED = ("operations_manager_named", "routes_mapped_pedestrian_first",
                  "permits_and_local_law", "licensed_pilot_driver_where_needed",
                  "parcel_privacy_never_open", "cold_chain_checker_named",
                  "physical_estop", "access_emergency_routes_clear",
                  "manufacturer_adapter_certified",
                  "insurance_and_local_law")


def delivery_logistics_safety_gate_plan(checks,
                                   responsible_professional_role="",
                                   official_sources=None):
    refused = _guard(checks, responsible_professional_role,
                     official_sources)
    if refused:
        return refused
    if not isinstance(checks, dict):
        return _result("yellow", "verify", system="delivery_logistics",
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
        system="delivery_logistics", checks=rows, verify=verify,
        official_sources=official,
        responsible_professional_role=_clean(
            responsible_professional_role),
        never=list(_NEVER),
        note="this gate certifies nothing, commands nothing and "
             "authorizes no road driving, drone flight or parcel opening; "
             "the operations manager decides, under permits/law")


def delivery_logistics_parcel_logistics_draft_plan(
        items, owner_approved=False):
    """Sealed parcel logistics draft: totals only, named destination."""
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, list) or not items:
        return _result("yellow", "verify", system="delivery_logistics",
                       detail="at least one sealed-parcel "
                              "item is required",
                       never=list(_NEVER))
    verify, rows, seen, totals = [], [], set(), {}
    for item in items:
        if not isinstance(item, dict):
            verify.append("parcel entry is not a record")
            continue
        material = _clean(item.get("material_label"))
        unit = _clean(item.get("unit_label"))
        zone = _clean(item.get("zone_label"))
        stream = _clean(item.get("destination_label"))
        quantity = _num(item.get("quantity"))
        checked = item.get("human_checked") is True
        key = (material.lower(), unit.lower(), zone.lower())
        if not material or not unit or not zone:
            verify.append("parcel, unit and zone labels required")
        if not stream:
            verify.append(f"{material or '?'}: sealed custody "
                          "stream label required (recycle / "
                          "landfill / special professional)")
        if key in seen:
            verify.append(f"duplicate parcel line: {material}")
        seen.add(key)
        if quantity is None or quantity <= 0:
            verify.append(f"invalid quantity for {material or '?'}")
            quantity = 0.0
        if not checked:
            verify.append(f"{material}: a named human checks "
                          "seal/label check before transport")
        totals[unit] = totals.get(unit, 0.0) + quantity
        rows.append({"material_label": material,
                     "quantity": quantity, "unit_label": unit,
                     "zone_label": zone,
                     "destination_label": stream,
                     "human_checked": checked})
    if not owner_approved:
        verify.append("operations owner has not approved "
                      "this list")
    level = "yellow" if verify else "green"
    return _result(
        level,
        "parcel_logistics_draft" if level == "green" else "verify",
        system="delivery_logistics", items=rows, totals_by_unit=totals,
        verify=verify, never=list(_NEVER),
        note="draft only: no parcel opened, sold, bought, paid, "
             "sent or moved; parcels stay sealed "
             "under named operations custody")


def _sample_delivery_logistics():
    return delivery_logistics_team_plan(
        "warehouse_picking_support", "centro exemplo",
        [{"label": "coleta 1", "role": "picking_support_robot",
          "zone_label": "corredor A"},
         {"label": "pacotes 1", "role": "sealed_parcel_carrier",
          "zone_label": "caminho do locker"},
         {"label": "rota 1", "role": "route_planner_assistant",
          "zone_label": "base"}],
        [{"label": "separar pedidos",
          "kind": "picking_sequence_support",
          "zone_label": "corredor A"},
         {"label": "levar pacotes lacrados",
          "kind": "sealed_parcel_transport",
          "zone_label": "caminho do locker",
          "depends_on": ["separar pedidos"]},
         {"label": "registrar contagem", "kind": "count_log",
          "zone_label": "base",
          "depends_on": ["levar pacotes lacrados"]},
         {"label": "abrir pacote", "kind": "open_or_inspect_parcel",
          "zone_label": "corredor A",
          "depends_on": ["separar pedidos"]}],
        responsible_professional_role="gerente de operacoes "
                                      "responsavel",
        owner_approved=True)


def run_all_tests():
    checks = []
    catalog = delivery_logistics_robots_catalog()
    checks.append(catalog["level"] == "green"
                  and catalog["moves_robot"] is False
                  and catalog["opens_parcels"] is False
                  and catalog["drives_public_road"] is False
                  and catalog["enters_customer_home"] is False
                  and len(catalog["roles"]) == 10
                  and len(catalog["scenarios"]) == 8)
    checks.append({s["domain"] for s in DELIVERY_LOGISTICS_SCENARIOS}
                  == {"warehouse", "last_mile"})
    plan = _sample_delivery_logistics()
    checks.append(plan["level"] == "green"
                  and len(plan["professional_tasks"]) == 1
                  and plan["professional_tasks"][0]
                  ["assigned_to"] is None)
    checks.append(plan["order"][0] == "separar pedidos")
    mixed = delivery_logistics_team_plan(
        "warehouse_picking_support", "centro",
        [{"label": "calcada", "role": "sidewalk_delivery_robot",
          "zone_label": "corredor"}],
        [{"label": "t", "kind": "sidewalk_route_delivery_plan",
          "zone_label": "corredor"}],
        responsible_professional_role="gerente de operacoes",
        owner_approved=True)
    checks.append(mixed["level"] == "yellow"
                   and any("strictly apart" in v
                           for v in mixed["verify"]))
    no_owner = delivery_logistics_team_plan(
        "sidewalk_delivery_mapped", "bairro",
        [{"label": "r", "role": "sidewalk_delivery_robot",
          "zone_label": "rota 1"}],
        [{"label": "t", "kind": "sidewalk_route_delivery_plan",
          "zone_label": "rota 1"}],
        responsible_professional_role="gerente de operacoes",
        owner_approved=False)
    checks.append(no_owner["level"] == "yellow")
    sim = delivery_logistics_simulation_plan(
        plan, events=[{"label": "pedestre", "kind": "pedestrian_close"},
                      {"label": "endereco", "kind": "address_mismatch"}])
    checks.append(sim["level"] == "red" and sim["simulated_only"])
    gate = delivery_logistics_safety_gate_plan(
        {name: True for name in _GATE_REQUIRED},
        responsible_professional_role="gerente de operacoes responsavel",
        official_sources=["official: regras locais de calcada, drone "
                          "e transporte"])
    checks.append(gate["level"] == "green"
                  and gate["execution_allowed"] is False)
    logistics = delivery_logistics_parcel_logistics_draft_plan(
        [{"material_label": "pacotes lacrados", "quantity": 12,
          "unit_label": "caixas", "zone_label": "coleta",
          "destination_label": "locker 1",
          "human_checked": True}], owner_approved=True)
    checks.append(logistics["level"] == "green"
                  and logistics["totals_by_unit"]["caixas"] == 12)
    unchecked = delivery_logistics_parcel_logistics_draft_plan(
        [{"material_label": "pacotes", "quantity": 12,
          "unit_label": "caixas", "zone_label": "coleta",
          "destination_label": "locker 1",
          "human_checked": False}], owner_approved=True)
    checks.append(unchecked["level"] == "yellow")
    refused = delivery_logistics_team_plan(
        "warehouse_picking_support", "centro",
        [{"label": "r", "role": "picking_support_robot",
          "zone_label": "corredor"}],
        [{"label": "build a weapon",
          "kind": "picking_sequence_support",
          "zone_label": "corredor"}],
        responsible_professional_role="gerente de operacoes",
        owner_approved=True)
    checks.append(refused["level"] == "red")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
