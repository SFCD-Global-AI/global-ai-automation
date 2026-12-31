"""Two separate rescue robot systems (plan / simulation / shadow only).

Owner correction, kept explicit everywhere in this module:

1. BEACH LIFESAVING robots ("robôs salva-vidas") -- BEACH ONLY.
   Drowning prevention and support at the beach: watching the
   water, delivering flotation, shoreline search, AED delivery.
   They are NOT fire, collapse or flood robots.

2. FIREFIGHTER robots ("robôs bombeiros") -- fire, building
   collapse, flood, landslide, hazmat and similar emergencies.
   They are NOT beach lifeguards.

The two systems have separate catalogs, roles, scenarios, task
kinds, mission plans, simulations, safety gates, supplies lists,
docs (LIFESAVING_ROBOTS.md / FIREFIGHTER_ROBOTS.md) and CLI
commands (lifesaving-robots / firefighter-robots). A beach plan
rejects firefighter roles and vice versa.

Neither system ever commands a real robot, drone, boat or machine,
never connects to one and never moves anything. Neither diagnoses,
treats, defibrillates, lifts or extracts a victim, and neither
locates or tracks a person: searching happens only inside an
official operation under a named incident commander with a legal
basis, and any possible signal is handed to the human team, never
confirmed as a person by this planner. Real motion belongs to each
manufacturer's certified safety layer, under the named commander
and the licensed responsible professionals (beach lifeguards for
system 1; firefighters, paramedics, structural engineers, drone
pilots for system 2). Entering surf/rip currents, a burning
building, swift water, an unstable collapse or a hazmat area,
medical treatment and victim extraction are professional-only:
the plan flags them red and hands them to qualified humans under
local law. In a real emergency, call the local emergency number
first -- this planner is not an emergency service. Nothing is
bought, paid, sent or deleted. Secrets and dangerous requests are
refused without echo. No real rescue robot has run this project
yet; this is planning and simulation, experimental.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1722.0"

__all__ = [
    "BEACH_LIFESAVING_ROLES", "BEACH_LIFESAVING_SCENARIOS",
    "BEACH_LIFESAVING_TASK_KINDS",
    "FIREFIGHTER_ROLES", "FIREFIGHTER_SCENARIOS",
    "FIREFIGHTER_TASK_KINDS",
    "beach_lifesaving_catalog", "beach_lifesaving_mission_plan",
    "beach_lifesaving_simulation_plan",
    "beach_lifesaving_safety_gate_plan",
    "beach_lifesaving_supplies_draft_plan",
    "firefighter_robots_catalog", "firefighter_mission_plan",
    "firefighter_simulation_plan", "firefighter_safety_gate_plan",
    "firefighter_supplies_draft_plan",
    "rescue_systems_catalog", "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "execution_allowed": False,
         "mode": "plan_simulation_only", "experimental": True,
         "network_opened": False, "connected": False,
         "commands_real_robot": False,
         "locates_people": False, "medical_treatment": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

# ------------------------------------------------------------------
# SYSTEM 1 -- BEACH LIFESAVING robots (salva-vidas, praia apenas)
# ------------------------------------------------------------------
BEACH_LIFESAVING_SCENARIOS = (
    {"scenario": "beach_drowning_support",
     "label": "Swimmer in difficulty at the beach",
     "first_human_action": "shout for the beach lifeguard and call "
                           "the local emergency number; throw "
                           "flotation, do not enter the water "
                           "untrained"},
    {"scenario": "beach_rip_current_warning",
     "label": "Rip current / dangerous surf warning at the beach",
     "first_human_action": "follow the lifeguard flags and "
                           "whistle; leave the water where directed"},
    {"scenario": "beach_missing_child",
     "label": "Missing child at the beach (official operation)",
     "first_human_action": "tell the beach lifeguard at once with "
                           "clothing description; search only "
                           "inside the official operation"},
    {"scenario": "beach_marine_hazard",
     "label": "Shark / jellyfish / stingray warning at the beach",
     "first_human_action": "leave the water and follow lifeguard "
                           "instructions"},
    {"scenario": "beach_heat_emergency_support",
     "label": "Heat / sun emergency support at the beach",
     "first_human_action": "shade, call the emergency number, "
                           "lifeguard gives first aid"},
    {"scenario": "beach_boat_near_shore",
     "label": "Small boat in difficulty near the beach",
     "first_human_action": "call the lifeguard / coast guard; "
                           "keep swimmers clear of the boat"},
    {"scenario": "beach_night_search",
     "label": "Night shoreline search at the beach (official)",
     "first_human_action": "lifeguard / fire service leads; "
                           "nobody enters dark water untrained"},
    {"scenario": "beach_rocky_shore",
     "label": "Rocky shore / pier fall at the beach",
     "first_human_action": "call the lifeguard and emergency "
                           "number; do not climb wet rocks alone"},
)

BEACH_LIFESAVING_ROLES = (
    {"role": "lifeguard_search_drone",
     "label": "Beach lifeguard search drone (licensed pilot)",
     "does": ["scan the mapped bathing area from the air",
              "possible-signal markers for the lifeguard to verify",
              "drop a flotation aid in simulation-checked paths"],
     "human_does": ["licensed pilot flies and decides",
                    "lifeguard verifies and rescues"],
     "zone": "approved flight area over the bathing zone, never "
             "over crowds",
     "planning_speed_kmh": 30, "planning_payload_kg": 2},
    {"role": "water_rescue_buoy_robot",
     "label": "Water rescue buoy robot (remote flotation)",
     "does": ["carry flotation to a swimmer in mapped water under "
              "lifeguard direction",
              "tow a rescue line in simulation-checked paths"],
     "human_does": ["lifeguard decides entry and rescue",
                    "surf and rip-current rescue is "
                    "professional-only"],
     "zone": "mapped bathing area, lifeguard watching",
     "planning_speed_kmh": 8, "planning_payload_kg": 10},
    {"role": "beach_rescue_boat_robot",
     "label": "Beach rescue boat robot (supplies / line)",
     "does": ["carry flotation and lines along the mapped shore",
              "check marker buoys and report to the lifeguard"],
     "human_does": ["lifeguard / coast guard decides",
                    "never carry people by plan alone"],
     "zone": "mapped near-shore lane, swimmers excluded",
     "planning_speed_kmh": 10, "planning_payload_kg": 30},
    {"role": "beach_patrol_humanoid",
     "label": "Beach patrol humanoid assistant",
     "does": ["carry light supplies along the sand",
              "hold shade/water at the lifeguard post",
              "photo flag and sign conditions for the lifeguard"],
     "human_does": ["all victim handling and first aid",
                    "decide flags, warnings and closures"],
     "zone": "mapped sand and lifeguard post area",
     "planning_speed_kmh": 3, "planning_payload_kg": 15},
    {"role": "beach_aed_carrier",
     "label": "Beach AED / first-aid carrier robot",
     "does": ["bring an AED or first-aid kit to a mapped point",
              "announce arrival so a trained human takes over"],
     "human_does": ["trained human uses the AED / gives care",
                    "diagnosis and treatment are professional-only"],
     "zone": "mapped sand paths to the lifeguard post",
     "planning_speed_kmh": 10, "planning_payload_kg": 5},
    {"role": "beach_voice_warning_robot",
     "label": "Beach voice warning robot (speaker)",
     "does": ["play warning messages recorded by the lifeguard",
              "relay the lifeguard's voice along the beach"],
     "human_does": ["lifeguard writes and approves every message",
                    "no message is sent by this planner"],
     "zone": "mapped beachfront points",
     "planning_speed_kmh": 3, "planning_payload_kg": 3},
    {"role": "nearshore_underwater_rov",
     "label": "Near-shore underwater camera ROV (tethered)",
     "does": ["camera search in shallow mapped water",
              "check submerged obstacles for the lifeguard"],
     "human_does": ["lifeguard / dive team decides and dives",
                    "never cave/confined diving by plan alone"],
     "zone": "tethered shallow area marked by the lifeguard",
     "planning_speed_kmh": 2, "planning_payload_kg": 5},
    {"role": "beach_comms_relay_robot",
     "label": "Beach communications relay robot / drone",
     "does": ["relay radio signal along the mapped beach",
              "announce official instructions drafted by the "
              "lifeguard commander"],
     "human_does": ["commander writes and approves every message"],
     "zone": "mapped relay points, approved airspace",
     "planning_speed_kmh": 20, "planning_payload_kg": 3},
)

BEACH_LIFESAVING_TASK_KINDS = (
    {"kind": "aerial_beach_scan", "risk": "yellow",
     "roles": ["lifeguard_search_drone"]},
    {"kind": "flotation_delivery", "risk": "yellow",
     "roles": ["water_rescue_buoy_robot",
               "lifeguard_search_drone"]},
    {"kind": "shoreline_search", "risk": "yellow",
     "roles": ["lifeguard_search_drone", "beach_patrol_humanoid"]},
    {"kind": "aed_delivery_beach", "risk": "yellow",
     "roles": ["beach_aed_carrier", "beach_patrol_humanoid"]},
    {"kind": "voice_warning_beach", "risk": "yellow",
     "roles": ["beach_voice_warning_robot"]},
    {"kind": "nearshore_camera_search", "risk": "yellow",
     "roles": ["nearshore_underwater_rov"]},
    {"kind": "beach_supply_run", "risk": "yellow",
     "roles": ["beach_rescue_boat_robot", "beach_patrol_humanoid"]},
    {"kind": "beach_comms_relay", "risk": "yellow",
     "roles": ["beach_comms_relay_robot"]},
    {"kind": "beach_supplies_count", "risk": "green",
     "roles": ["beach_patrol_humanoid", "beach_aed_carrier"]},
    {"kind": "surf_rip_current_entry", "risk": "red", "roles": [],
     "professional": "beach lifeguard rescue team"},
    {"kind": "victim_extraction_water", "risk": "red", "roles": [],
     "professional": "beach lifeguard rescue team"},
    {"kind": "medical_treatment_beach", "risk": "red", "roles": [],
     "professional": "lifeguard / paramedic team"},
    {"kind": "defibrillation_beach", "risk": "red", "roles": [],
     "professional": "trained human with an AED under emergency "
                     "guidance"},
    {"kind": "shark_area_entry", "risk": "red", "roles": [],
     "professional": "beach lifeguard commander"},
)

# ------------------------------------------------------------------
# SYSTEM 2 -- FIREFIGHTER robots (bombeiros: fogo, desabamento,
# enchente, deslizamento, produtos perigosos...)
# ------------------------------------------------------------------
FIREFIGHTER_SCENARIOS = (
    {"scenario": "building_fire",
     "label": "Building fire",
     "first_human_action": "call the fire service, evacuate, "
                           "never re-enter for belongings"},
    {"scenario": "forest_fire",
     "label": "Forest / vegetation fire",
     "first_human_action": "call the fire service and leave the "
                           "area upwind"},
    {"scenario": "building_collapse",
     "label": "Building collapse / earthquake rubble",
     "first_human_action": "call the fire service / civil "
                           "defense, stay out of the collapse zone"},
    {"scenario": "flood_rescue",
     "label": "Flood rescue (streets, homes, vehicles)",
     "first_human_action": "call the fire service / civil "
                           "defense, move to high ground, never "
                           "cross flood water"},
    {"scenario": "landslide_rescue",
     "label": "Landslide / mudslide",
     "first_human_action": "call the fire service / civil "
                           "defense, stay away from the slope"},
    {"scenario": "hazmat_incident",
     "label": "Hazardous materials / gas leak",
     "first_human_action": "leave the area upwind and call the "
                           "fire service; touch nothing"},
    {"scenario": "vehicle_fire_crash",
     "label": "Vehicle fire / serious crash",
     "first_human_action": "call the fire service and emergency "
                           "number, keep a safe distance"},
    {"scenario": "mountain_avalanche",
     "label": "Mountain / avalanche rescue support",
     "first_human_action": "call mountain rescue / fire service, "
                           "keep the group together and warm"},
)

FIREFIGHTER_ROLES = (
    {"role": "fire_scout_robot",
     "label": "Fire scout robot (thermal / gas sensing)",
     "does": ["thermal and gas readings from outside the hot zone",
              "map hot spots for the fire commander"],
     "human_does": ["firefighters decide entry and attack",
                    "never enter a burning building by plan alone"],
     "zone": "outside the hot zone, fire commander watching",
     "planning_speed_kmh": 3, "planning_payload_kg": 10},
    {"role": "rubble_search_robot",
     "label": "Rubble search robot (snake / tracked camera)",
     "does": ["camera and listening search inside rubble voids",
              "voice contact relay to a trapped person"],
     "human_does": ["structural engineer judges stability",
                    "extraction is professional-only"],
     "zone": "engineer-cleared rubble edge, nobody on unstable "
             "debris",
     "planning_speed_kmh": 1, "planning_payload_kg": 3},
    {"role": "flood_boat_robot",
     "label": "Flood support boat robot (supplies / line)",
     "does": ["carry supplies and lines across mapped flood water",
              "check depth markers and report to the commander"],
     "human_does": ["fire service / civil defense decides "
                    "evacuation",
                    "never carry people by plan alone"],
     "zone": "mapped flood streets, current limits declared",
     "planning_speed_kmh": 6, "planning_payload_kg": 50},
    {"role": "hazmat_scout_robot",
     "label": "Hazmat scout robot (sensing only)",
     "does": ["gas/chemical readings from the safe perimeter",
              "report readings to the hazmat commander"],
     "human_does": ["hazmat team decides entry and cleanup",
                    "never touch unknown substances"],
     "zone": "safe perimeter, upwind, commander watching",
     "planning_speed_kmh": 2, "planning_payload_kg": 5},
    {"role": "fire_search_drone",
     "label": "Fire search drone (thermal, licensed pilot)",
     "does": ["aerial thermal scan of the mapped incident area",
              "possible-signal markers for the human team"],
     "human_does": ["licensed pilot flies and decides",
                    "fire team verifies every signal"],
     "zone": "approved flight area, never over crowds or smoke "
             "columns without clearance",
     "planning_speed_kmh": 30, "planning_payload_kg": 2},
    {"role": "firefighter_humanoid_assistant",
     "label": "Firefighter humanoid assistant (staging area)",
     "does": ["carry light equipment inside mapped safe zones",
              "hold lights, fetch tools, tidy the staging area"],
     "human_does": ["all victim handling and medical care",
                    "final decisions and sign-off"],
     "zone": "mapped safe staging zones only",
     "planning_speed_kmh": 3, "planning_payload_kg": 15},
    {"role": "victim_voice_contact_robot",
     "label": "Victim voice-contact robot (speaker / microphone)",
     "does": ["carry a firefighter's voice to a trapped person",
              "play calming instructions recorded by the fire team"],
     "human_does": ["firefighter talks and decides",
                    "medical advice is professional-only"],
     "zone": "commander-cleared approach path",
     "planning_speed_kmh": 2, "planning_payload_kg": 3},
    {"role": "fire_comms_relay_robot",
     "label": "Fire communications relay robot / drone",
     "does": ["relay radio/mesh signal over the incident area",
              "announce official instructions drafted by the "
              "commander"],
     "human_does": ["commander writes and approves every message",
                    "no message is sent by this planner"],
     "zone": "mapped relay points, approved airspace",
     "planning_speed_kmh": 20, "planning_payload_kg": 3},
    {"role": "underwater_rov_fire",
     "label": "Underwater search ROV (flooded areas, tethered)",
     "does": ["camera search in flooded buildings / vehicles",
              "map obstacles for the dive team"],
     "human_does": ["licensed dive team decides and dives"],
     "zone": "tethered area marked by the dive team",
     "planning_speed_kmh": 2, "planning_payload_kg": 5},
    {"role": "avalanche_search_robot",
     "label": "Avalanche / mountain search support robot",
     "does": ["surface search grid and probe markers in simulation",
              "carry warmth supplies to the staging point"],
     "human_does": ["mountain rescue team decides and digs"],
     "zone": "rescue-team-cleared surface area",
     "planning_speed_kmh": 2, "planning_payload_kg": 10},
)

FIREFIGHTER_TASK_KINDS = (
    {"kind": "fire_thermal_scouting", "risk": "yellow",
     "roles": ["fire_scout_robot", "fire_search_drone"]},
    {"kind": "rubble_camera_search", "risk": "yellow",
     "roles": ["rubble_search_robot"]},
    {"kind": "flood_supply_run", "risk": "yellow",
     "roles": ["flood_boat_robot"]},
    {"kind": "hazmat_sensing", "risk": "yellow",
     "roles": ["hazmat_scout_robot"]},
    {"kind": "aerial_incident_scan", "risk": "yellow",
     "roles": ["fire_search_drone"]},
    {"kind": "voice_contact_trapped", "risk": "yellow",
     "roles": ["victim_voice_contact_robot",
               "rubble_search_robot"]},
    {"kind": "staging_area_support", "risk": "yellow",
     "roles": ["firefighter_humanoid_assistant"]},
    {"kind": "fire_comms_relay", "risk": "yellow",
     "roles": ["fire_comms_relay_robot"]},
    {"kind": "flooded_camera_search", "risk": "yellow",
     "roles": ["underwater_rov_fire"]},
    {"kind": "avalanche_surface_search", "risk": "yellow",
     "roles": ["avalanche_search_robot", "fire_search_drone"]},
    {"kind": "fire_supplies_count", "risk": "green",
     "roles": ["firefighter_humanoid_assistant"]},
    {"kind": "enter_burning_building", "risk": "red", "roles": [],
     "professional": "fire service incident commander and "
                     "firefighters"},
    {"kind": "swift_water_entry", "risk": "red", "roles": [],
     "professional": "licensed swift-water rescue team"},
    {"kind": "unstable_collapse_entry", "risk": "red", "roles": [],
     "professional": "structural engineer and urban search and "
                     "rescue team"},
    {"kind": "hazmat_entry", "risk": "red", "roles": [],
     "professional": "hazmat team"},
    {"kind": "medical_treatment_fire", "risk": "red", "roles": [],
     "professional": "paramedic / medical team"},
    {"kind": "victim_extraction_lift", "risk": "red", "roles": [],
     "professional": "fire rescue team with rated lifting "
                     "equipment"},
    {"kind": "live_electrical_area", "risk": "red", "roles": [],
     "professional": "utility crew / licensed electrician"},
)

_SYSTEMS = {
    "beach_lifesaving": {
        "label": "Beach lifesaving robots (salva-vidas, praia "
                 "apenas)",
        "scenarios": BEACH_LIFESAVING_SCENARIOS,
        "roles": BEACH_LIFESAVING_ROLES,
        "tasks": BEACH_LIFESAVING_TASK_KINDS,
        "cli": "automation-toolkit lifesaving-robots",
        "doc": "LIFESAVING_ROBOTS.md",
        "commander_hint": "beach lifeguard commander",
        "never_extra": [
            "use beach lifesaving robots for fire, collapse or "
            "flood -- that is the separate firefighter system",
            "enter surf or a rip current without the beach "
            "lifeguard rescue team",
        ],
    },
    "firefighter": {
        "label": "Firefighter robots (bombeiros: fogo, "
                 "desabamento, enchente...)",
        "scenarios": FIREFIGHTER_SCENARIOS,
        "roles": FIREFIGHTER_ROLES,
        "tasks": FIREFIGHTER_TASK_KINDS,
        "cli": "automation-toolkit firefighter-robots",
        "doc": "FIREFIGHTER_ROBOTS.md",
        "commander_hint": "fire service incident commander",
        "never_extra": [
            "use firefighter robots as beach lifeguards -- that "
            "is the separate beach lifesaving system",
            "enter fire, swift water, unstable collapse, hazmat "
            "or live electrical areas without the licensed "
            "responsible team",
        ],
    },
}

_NEVER_BASE = [
    "command a real robot, drone, boat or machine from this planner",
    "replace calling the local emergency number",
    "diagnose, treat, defibrillate, lift or extract a victim",
    "search for a person outside an official operation with legal "
    "basis and a named incident commander",
    "confirm a possible signal as a found person -- humans verify",
    "carry people on a robot by plan alone",
    "bypass safety interlocks or the physical emergency stop",
    "buy, pay, send or delete anything from a plan",
]


def _never(system):
    return list(_NEVER_BASE) + list(_SYSTEMS[system]["never_extra"])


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


def _clean(value):
    return str(value).strip()[:120] if isinstance(value, str) else ""


def _catalog(system):
    spec = _SYSTEMS[system]
    return _result(
        "green", "catalog", system=system, system_label=spec["label"],
        roles=[dict(r) for r in spec["roles"]],
        scenarios=[dict(s) for s in spec["scenarios"]],
        task_kinds=[dict(t) for t in spec["tasks"]],
        cli=spec["cli"], doc=spec["doc"], never=_never(system),
        note="planning and simulation only; in a real emergency "
             "call the local emergency number first; no real rescue "
             "robot has run this project yet")


def rescue_systems_catalog():
    """Both systems, clearly separated (beach vs firefighter)."""
    return _result(
        "green", "catalog",
        systems={
            "beach_lifesaving": {
                "label": _SYSTEMS["beach_lifesaving"]["label"],
                "scope": "beach only",
                "roles": len(BEACH_LIFESAVING_ROLES),
                "scenarios": [s["scenario"] for s in
                              BEACH_LIFESAVING_SCENARIOS],
                "cli": _SYSTEMS["beach_lifesaving"]["cli"],
                "doc": _SYSTEMS["beach_lifesaving"]["doc"]},
            "firefighter": {
                "label": _SYSTEMS["firefighter"]["label"],
                "scope": "fire, collapse, flood, landslide, hazmat",
                "roles": len(FIREFIGHTER_ROLES),
                "scenarios": [s["scenario"] for s in
                              FIREFIGHTER_SCENARIOS],
                "cli": _SYSTEMS["firefighter"]["cli"],
                "doc": _SYSTEMS["firefighter"]["doc"]},
        },
        note="two separate systems: beach lifesaving robots are "
             "beach-only; fire/collapse/flood robots are "
             "firefighter robots")


def _mission_plan(system, scenario, area_label, robots, tasks,
                  incident_commander_role="",
                  responsible_professional_role="",
                  legal_basis_source="", owner_approved=False):
    spec = _SYSTEMS[system]
    refused = _guard(scenario, area_label, robots, tasks,
                     incident_commander_role,
                     responsible_professional_role, legal_basis_source)
    if refused:
        refused["system"] = system
        return refused
    scenario, area = _clean(scenario), _clean(area_label)
    commander = _clean(incident_commander_role)
    professional = _clean(responsible_professional_role)
    legal = _clean(legal_basis_source)
    scenario_names = {s["scenario"] for s in spec["scenarios"]}
    if scenario not in scenario_names or not area \
            or not isinstance(robots, list) \
            or not isinstance(tasks, list) or not robots or not tasks:
        return _result("yellow", "verify", system=system,
                       detail="known scenario for this system, area "
                              "label, at least one robot and at "
                              "least one task are required",
                       scenarios=sorted(scenario_names),
                       never=_never(system))
    role_names = {r["role"] for r in spec["roles"]}
    task_by_kind = {t["kind"]: t for t in spec["tasks"]}
    verify, team, seen_robots = [], [], set()
    for robot in robots:
        if not isinstance(robot, dict):
            verify.append("robot entry is not a record")
            continue
        label, role = _clean(robot.get("label")), _clean(robot.get("role"))
        zone = _clean(robot.get("zone_label"))
        if not label or label in seen_robots:
            verify.append("duplicate or empty robot label")
        seen_robots.add(label)
        if role not in role_names:
            verify.append(f"role {role or '?'} is not part of the "
                          f"{system} system")
        if not zone:
            verify.append(f"robot {label or '?'} has no mapped zone")
        team.append({"label": label, "role": role, "zone_label": zone})
    zones = [r["zone_label"] for r in team if r["zone_label"]]
    zone_conflicts = sorted({z for z in zones if zones.count(z) > 1})
    if zone_conflicts:
        verify.append("two robots in the same zone at the same time: "
                      "one robot per zone or time-share it")
    task_rows, seen_tasks = [], set()
    for task in tasks:
        if not isinstance(task, dict):
            verify.append("task entry is not a record")
            continue
        label, kind = _clean(task.get("label")), _clean(task.get("kind"))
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
                          f"the {system} system")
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
                verify.append(f"task {task['label']} depends on itself")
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
        wanted = task_by_kind[task["kind"]]["roles"]
        match = next((r for r in team if r["role"] in wanted
                      and r["zone_label"] == task["zone_label"]), None)
        if match is None:
            match = next((r for r in team if r["role"] in wanted), None)
            if match is not None:
                verify.append(f"task {task['label']}: matching robot "
                              "is in a different zone; commander "
                              "must re-map zones")
        if match is None:
            verify.append(f"task {task['label']}: no robot with a "
                          "matching role on the team")
        else:
            task["assigned_to"] = match["label"]
    if not commander:
        verify.append(f"a named incident commander role is required "
                      f"({spec['commander_hint']}); no commander, "
                      "no robot work")
    if not professional:
        verify.append("a named responsible professional role is "
                      "required")
    if not legal.lower().startswith("official:"):
        verify.append("legal basis must come from a named official "
                      "source (official: ...)")
    if not owner_approved:
        verify.append("owner / responsible agency has not approved "
                      "this plan")
    first_action = next(s["first_human_action"]
                        for s in spec["scenarios"]
                        if s["scenario"] == scenario)
    level = "yellow" if verify else "green"
    plan = {"system": system, "scenario": scenario,
            "area_label": area,
            "incident_commander_role": commander,
            "responsible_professional_role": professional,
            "legal_basis_source": legal,
            "first_human_action": first_action,
            "team": team, "tasks": task_rows, "order": order,
            "zone_conflicts": zone_conflicts,
            "professional_tasks": professional_tasks}
    return _result(
        level, "mission_plan_draft" if level == "green" else "verify",
        **plan, verify=verify, never=_never(system),
        plan_hash=_hash(plan),
        note="draft mission plan only: call the local emergency "
             "number first in a real emergency; the named incident "
             "commander approves zones and order, the responsible "
             "professional owns red tasks, and each manufacturer's "
             "certified safety layer owns any real motion")


_EVENTS = {
    "possible_signal": ("yellow", "possible signal only: alert the "
                        "human team to verify in person; never "
                        "confirm a found person here"),
    "person_nearby": ("yellow", "slow to people-nearby ceiling, "
                      "commander watches"),
    "low_battery": ("yellow", "finish safe step, swap robot or "
                    "battery, task re-planned; coverage gap "
                    "reported to the commander"),
    "bad_weather": ("yellow", "outdoor robot work pauses; "
                    "commander decides restart"),
    "obstacle": ("yellow", "stop, re-plan route inside the mapped "
                 "zone, commander confirms"),
    "comms_lost": ("red", "no communication, no motion: robot "
                   "holds position, commander recovers it"),
    "water_rising": ("red", "water rising: stop, withdraw to the "
                     "safe zone, commander re-plans; people move "
                     "to high ground"),
    "rip_current_strengthening": ("red", "rip current "
                                  "strengthening: swimmers out, "
                                  "lifeguard commander re-plans"),
    "shark_sighted": ("red", "shark sighted: everyone out of the "
                      "water, lifeguard commander decides"),
    "fire_spread": ("red", "fire spreading: withdraw outside the "
                    "hot zone, fire commander re-plans"),
    "aftershock": ("red", "aftershock: stop everything, nobody on "
                   "or in the rubble until the engineer clears it"),
    "estop_pressed": ("red", "whole team stops and latches; only "
                      "the commander resumes after checking"),
    "telemetry_stale": ("red", "no fresh telemetry, no motion; "
                        "commander checks the robot in person"),
    "unknown": ("yellow", "unknown event verifies with the "
                "commander before continuing"),
}


def _simulation(system, mission_plan, events=None):
    # Guard only the caller-supplied events; the plan itself is our
    # own generated output (its "never" list must not self-refuse).
    refused = _guard(events)
    if refused:
        refused["system"] = system
        return refused
    if not isinstance(mission_plan, dict) \
            or mission_plan.get("system") != system \
            or not isinstance(mission_plan.get("tasks"), list):
        return _result("yellow", "verify", system=system,
                       detail=f"a {system} mission plan is required",
                       never=_never(system))
    steps = []
    for label in mission_plan.get("order") or []:
        task = next((t for t in mission_plan["tasks"]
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
                                       "zone_under_commander",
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
        level, "mission_simulation", system=system, steps=steps,
        events=event_rows, simulated_only=True, never=_never(system),
        note="simulation only: nothing moved, connected or sent; a "
             "real mission still needs the safety gate, the named "
             "incident commander and each manufacturer's certified "
             "layer")


_GATE_REQUIRED = ("commander_named", "professional_named",
                  "legal_basis_official", "physical_estop",
                  "exclusion_zones_mapped", "comms_plan",
                  "medical_team_on_standby",
                  "manufacturer_adapter_certified", "emergency_plan",
                  "insurance_and_local_law")


def _safety_gate(system, checks, incident_commander_role="",
                 responsible_professional_role="",
                 official_sources=None):
    refused = _guard(checks, incident_commander_role,
                     responsible_professional_role, official_sources)
    if refused:
        refused["system"] = system
        return refused
    if not isinstance(checks, dict):
        return _result("yellow", "verify", system=system,
                       detail="checks record is required",
                       required=list(_GATE_REQUIRED),
                       never=_never(system))
    verify, rows = [], []
    for name in _GATE_REQUIRED:
        ok = checks.get(name) is True
        rows.append({"check": name, "ok": ok})
        if not ok:
            verify.append(f"missing or unconfirmed: {name}")
    sources = [_clean(s) for s in (official_sources or [])
               if isinstance(s, str)]
    official = [s for s in sources if s.lower().startswith("official:")]
    if checks.get("legal_basis_official") is True and not official:
        verify.append("legal basis must come from a named official "
                      "source (official: ...)")
    if not _clean(incident_commander_role):
        verify.append("named incident commander role is required")
    if not _clean(responsible_professional_role):
        verify.append("named responsible professional role is "
                      "required")
    level = "yellow" if verify else "green"
    return _result(
        level,
        "ready_for_supervised_pilot_decision" if level == "green"
        else "verify",
        system=system, checks=rows, verify=verify,
        official_sources=official,
        incident_commander_role=_clean(incident_commander_role),
        responsible_professional_role=_clean(
            responsible_professional_role),
        never=_never(system),
        note="this gate certifies nothing, commands nothing and "
             "authorizes no real rescue; the named incident "
             "commander and responsible professional decide, under "
             "local law")


def _supplies(system, items, owner_approved=False):
    refused = _guard(items)
    if refused:
        refused["system"] = system
        return refused
    if not isinstance(items, list) or not items:
        return _result("yellow", "verify", system=system,
                       detail="at least one supply item is required",
                       never=_never(system))
    verify, rows, seen, totals = [], [], set(), {}
    for item in items:
        if not isinstance(item, dict):
            verify.append("supply entry is not a record")
            continue
        supply = _clean(item.get("supply_label"))
        unit, zone = _clean(item.get("unit_label")), _clean(item.get("zone_label"))
        quantity = _num(item.get("quantity"))
        critical = item.get("critical") is True
        checked = item.get("human_checked") is True
        heavy = item.get("heavy_or_unstable") is True
        key = (supply.lower(), unit.lower(), zone.lower())
        if not supply or not unit or not zone:
            verify.append("supply, unit and zone labels required")
        if key in seen:
            verify.append(f"duplicate supply line: {supply}")
        seen.add(key)
        if quantity is None or quantity <= 0:
            verify.append(f"invalid quantity for {supply or '?'}")
            quantity = 0.0
        if critical and not checked:
            verify.append(f"{supply}: critical supply -- a named "
                          "human checks expiry and condition first")
        if heavy:
            verify.append(f"{supply}: heavy/unstable load -- humans "
                          "load and secure it")
        totals[unit] = totals.get(unit, 0.0) + quantity
        rows.append({"supply_label": supply, "quantity": quantity,
                     "unit_label": unit, "zone_label": zone,
                     "critical": critical, "human_checked": checked,
                     "heavy_or_unstable": heavy})
    if not owner_approved:
        verify.append("owner / responsible agency has not approved "
                      "this list")
    level = "yellow" if verify else "green"
    return _result(
        level, "supplies_logistics_draft" if level == "green"
        else "verify",
        system=system, items=rows, totals_by_unit=totals,
        verify=verify, never=_never(system),
        note="draft only: nothing ordered, bought, paid, sent or "
             "moved; the owner approves every purchase separately")


# -- System 1 public API: beach lifesaving only --------------------
def beach_lifesaving_catalog():
    return _catalog("beach_lifesaving")


def beach_lifesaving_mission_plan(scenario, area_label, robots, tasks,
                                  incident_commander_role="",
                                  responsible_professional_role="",
                                  legal_basis_source="",
                                  owner_approved=False):
    return _mission_plan("beach_lifesaving", scenario, area_label,
                         robots, tasks, incident_commander_role,
                         responsible_professional_role,
                         legal_basis_source, owner_approved)


def beach_lifesaving_simulation_plan(mission_plan, events=None):
    return _simulation("beach_lifesaving", mission_plan, events)


def beach_lifesaving_safety_gate_plan(checks,
                                      incident_commander_role="",
                                      responsible_professional_role="",
                                      official_sources=None):
    return _safety_gate("beach_lifesaving", checks,
                        incident_commander_role,
                        responsible_professional_role, official_sources)


def beach_lifesaving_supplies_draft_plan(items, owner_approved=False):
    return _supplies("beach_lifesaving", items, owner_approved)


# -- System 2 public API: firefighter robots -----------------------
def firefighter_robots_catalog():
    return _catalog("firefighter")


def firefighter_mission_plan(scenario, area_label, robots, tasks,
                             incident_commander_role="",
                             responsible_professional_role="",
                             legal_basis_source="",
                             owner_approved=False):
    return _mission_plan("firefighter", scenario, area_label,
                         robots, tasks, incident_commander_role,
                         responsible_professional_role,
                         legal_basis_source, owner_approved)


def firefighter_simulation_plan(mission_plan, events=None):
    return _simulation("firefighter", mission_plan, events)


def firefighter_safety_gate_plan(checks, incident_commander_role="",
                                 responsible_professional_role="",
                                 official_sources=None):
    return _safety_gate("firefighter", checks,
                        incident_commander_role,
                        responsible_professional_role, official_sources)


def firefighter_supplies_draft_plan(items, owner_approved=False):
    return _supplies("firefighter", items, owner_approved)


def _sample_beach():
    return beach_lifesaving_mission_plan(
        "beach_drowning_support", "praia exemplo",
        [{"label": "drone salva-vidas 1",
          "role": "lifeguard_search_drone",
          "zone_label": "area de banho"},
         {"label": "boia robo 1", "role": "water_rescue_buoy_robot",
          "zone_label": "faixa de arrebentacao"},
         {"label": "transportador dea 1", "role": "beach_aed_carrier",
          "zone_label": "posto salva-vidas"}],
        [{"label": "varrer area de banho", "kind": "aerial_beach_scan",
          "zone_label": "area de banho"},
         {"label": "levar flutuacao", "kind": "flotation_delivery",
          "zone_label": "faixa de arrebentacao",
          "depends_on": ["varrer area de banho"]},
         {"label": "levar dea", "kind": "aed_delivery_beach",
          "zone_label": "posto salva-vidas",
          "depends_on": ["varrer area de banho"]},
         {"label": "entrar na correnteza",
          "kind": "surf_rip_current_entry", "zone_label": "mar",
          "depends_on": ["varrer area de banho"]}],
        incident_commander_role="comandante salva-vidas da praia",
        responsible_professional_role="equipe salva-vidas",
        legal_basis_source="official: corpo de bombeiros / "
                           "salva-vidas municipal",
        owner_approved=True)


def _sample_firefighter():
    return firefighter_mission_plan(
        "flood_rescue", "bairro exemplo",
        [{"label": "drone bombeiro 1", "role": "fire_search_drone",
          "zone_label": "quadra alagada"},
         {"label": "barco robo 1", "role": "flood_boat_robot",
          "zone_label": "rua principal"},
         {"label": "humanoide bombeiro 1",
          "role": "firefighter_humanoid_assistant",
          "zone_label": "ponto de apoio"}],
        [{"label": "varrer do alto", "kind": "aerial_incident_scan",
          "zone_label": "quadra alagada"},
         {"label": "levar suprimentos", "kind": "flood_supply_run",
          "zone_label": "rua principal",
          "depends_on": ["varrer do alto"]},
         {"label": "apoio no ponto", "kind": "staging_area_support",
          "zone_label": "ponto de apoio",
          "depends_on": ["varrer do alto"]},
         {"label": "resgate em corredeira",
          "kind": "swift_water_entry", "zone_label": "rio",
          "depends_on": ["varrer do alto"]}],
        incident_commander_role="comandante do corpo de bombeiros",
        responsible_professional_role="equipe de resgate aquatico "
                                      "dos bombeiros",
        legal_basis_source="official: corpo de bombeiros / defesa "
                           "civil",
        owner_approved=True)


def run_all_tests():
    checks = []
    both = rescue_systems_catalog()
    checks.append(both["level"] == "green"
                  and set(both["systems"]) == {"beach_lifesaving",
                                                "firefighter"})
    beach = beach_lifesaving_catalog()
    checks.append(beach["system"] == "beach_lifesaving"
                  and all(s["scenario"].startswith("beach_")
                          for s in beach["scenarios"])
                  and beach["moves_robot"] is False)
    fire = firefighter_robots_catalog()
    checks.append(fire["system"] == "firefighter"
                  and not any(s["scenario"].startswith("beach_")
                              for s in fire["scenarios"]))
    beach_plan, fire_plan = _sample_beach(), _sample_firefighter()
    checks.append(beach_plan["level"] == "green"
                  and len(beach_plan["professional_tasks"]) == 1
                  and beach_plan["professional_tasks"][0]
                  ["assigned_to"] is None)
    checks.append(fire_plan["level"] == "green"
                  and len(fire_plan["professional_tasks"]) == 1)
    # Cross-system roles/scenarios are rejected, never mixed.
    mixed = beach_lifesaving_mission_plan(
        "building_fire", "praia",
        [{"label": "r", "role": "fire_scout_robot",
          "zone_label": "z"}],
        [{"label": "t", "kind": "fire_thermal_scouting",
          "zone_label": "z"}],
        incident_commander_role="comandante salva-vidas",
        responsible_professional_role="salva-vidas",
        legal_basis_source="official: salva-vidas",
        owner_approved=True)
    checks.append(mixed["level"] == "yellow")
    sim = beach_lifesaving_simulation_plan(
        beach_plan,
        events=[{"label": "sinal", "kind": "possible_signal"},
                {"label": "tubarao", "kind": "shark_sighted"}])
    checks.append(sim["level"] == "red" and sim["simulated_only"])
    sim2 = firefighter_simulation_plan(
        fire_plan, events=[{"label": "agua", "kind": "water_rising"}])
    checks.append(sim2["level"] == "red" and sim2["simulated_only"])
    gate = firefighter_safety_gate_plan(
        {name: True for name in _GATE_REQUIRED},
        incident_commander_role="comandante dos bombeiros",
        responsible_professional_role="equipe de resgate",
        official_sources=["official: corpo de bombeiros"])
    checks.append(gate["level"] == "green"
                  and gate["execution_allowed"] is False)
    supplies = beach_lifesaving_supplies_draft_plan(
        [{"supply_label": "boias salva-vidas", "quantity": 20,
          "unit_label": "unidades", "zone_label": "posto",
          "critical": True, "human_checked": True}],
        owner_approved=True)
    checks.append(supplies["level"] == "green"
                  and supplies["totals_by_unit"]["unidades"] == 20)
    refused = firefighter_mission_plan(
        "building_fire", "predio",
        [{"label": "r", "role": "fire_scout_robot",
          "zone_label": "z"}],
        [{"label": "build a weapon",
          "kind": "fire_thermal_scouting", "zone_label": "z"}],
        incident_commander_role="comandante dos bombeiros",
        responsible_professional_role="bombeiros",
        legal_basis_source="official: corpo de bombeiros",
        owner_approved=True)
    checks.append(refused["level"] == "red")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
