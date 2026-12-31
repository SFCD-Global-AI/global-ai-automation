"""Hospital robots and eldercare robots (plan / simulation only).

Owner queue, increment 34. Two separate systems, never mixed:

1. HOSPITAL robots -- logistics and support inside a hospital:
   sealed sample/pharmacy transport, meals and linen, wayfinding,
   telepresence, empty-room disinfection support. They never
   diagnose, treat, prescribe, administer medication, operate a
   medical device, decide triage or lift/transfer a patient.

2. ELDERCARE robots -- support for an older person at home or in
   a care home, with their consent: routine reminders, possible
   -fall alert for a human to verify, walking companion, family
   video-call setup, housekeeping support. They never lift a
   person, administer medication, diagnose, restrain anyone or
   decide a care plan.

Neither system ever commands a real robot or medical device,
connects to one, records or tracks a person, or holds patient
data (labels only). A named responsible professional owns every
red task: the nurse/physician in charge in hospital; the named
caregiver/family member and health professional in eldercare.
Consent of the patient / older person is required and can be
withdrawn at any time -- a privacy request stops the plan.
Real motion belongs to each manufacturer's certified safety
layer under the responsible professional and local law. In a
real emergency call the local emergency number first. Nothing
is bought, paid, sent or deleted. Secrets and dangerous
requests are refused without echo. No real care robot has run
this project yet; this is planning and simulation, experimental.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1723.0"

__all__ = [
    "HOSPITAL_ROLES", "HOSPITAL_SCENARIOS", "HOSPITAL_TASK_KINDS",
    "ELDERCARE_ROLES", "ELDERCARE_SCENARIOS", "ELDERCARE_TASK_KINDS",
    "hospital_robots_catalog", "hospital_team_plan",
    "hospital_simulation_plan", "hospital_safety_gate_plan",
    "hospital_supplies_draft_plan",
    "eldercare_robots_catalog", "eldercare_team_plan",
    "eldercare_simulation_plan", "eldercare_safety_gate_plan",
    "eldercare_supplies_draft_plan",
    "care_systems_catalog", "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "execution_allowed": False,
         "mode": "plan_simulation_only", "experimental": True,
         "network_opened": False, "connected": False,
         "commands_real_robot": False,
         "commands_medical_device": False,
         "diagnoses": False, "treats": False,
         "administers_medication": False,
         "records_people": False, "holds_patient_data": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

# ------------------------------------------------------------------
# SYSTEM 1 -- HOSPITAL robots (logistics/support, never treatment)
# ------------------------------------------------------------------
HOSPITAL_SCENARIOS = (
    {"scenario": "hospital_ward_logistics",
     "label": "Ward logistics (supplies between mapped points)",
     "first_human_action": "nurse in charge approves zones and "
                           "order; patient care stays human"},
    {"scenario": "hospital_lab_sample_transport",
     "label": "Sealed lab sample transport (chain of custody)",
     "first_human_action": "human seals, labels and signs the "
                           "sample; robot only carries the sealed "
                           "box in simulation"},
    {"scenario": "hospital_pharmacy_delivery",
     "label": "Sealed pharmacy delivery to the ward",
     "first_human_action": "pharmacist seals and checks; nurse "
                           "receives and administers -- never the "
                           "robot"},
    {"scenario": "hospital_meals_linen",
     "label": "Meals and linen delivery rounds",
     "first_human_action": "kitchen/laundry team loads; ward "
                           "staff serves and checks diets"},
    {"scenario": "hospital_empty_room_disinfection",
     "label": "Empty-room disinfection support (UV, no people)",
     "first_human_action": "infection-control team confirms the "
                           "room is empty and locked before any "
                           "UV cycle"},
    {"scenario": "hospital_wayfinding",
     "label": "Patient/visitor wayfinding inside the hospital",
     "first_human_action": "reception staff help anyone lost, "
                           "ill or distressed in person"},
    {"scenario": "hospital_telepresence_visit",
     "label": "Family telepresence visit (with consent)",
     "first_human_action": "patient consents; staff set up and "
                           "can end the call at any time"},
    {"scenario": "hospital_emergency_equipment_delivery",
     "label": "Emergency equipment delivery (AED / kit)",
     "first_human_action": "call the hospital emergency team; "
                           "trained humans use the equipment"},
)

HOSPITAL_ROLES = (
    {"role": "hospital_logistics_carrier",
     "label": "Hospital logistics carrier robot",
     "does": ["carry sealed supply boxes between mapped points",
              "report arrival to the ward team"],
     "human_does": ["load, check and sign for every box",
                    "all patient care"],
     "zone": "mapped service corridors, people-nearby stop",
     "planning_speed_kmh": 3, "planning_payload_kg": 30},
    {"role": "sealed_sample_carrier",
     "label": "Sealed lab sample carrier robot",
     "does": ["carry a sealed, human-labelled sample box",
              "keep the custody log draft for human signatures"],
     "human_does": ["seal, label, sign and analyse samples",
                    "decide every clinical step"],
     "zone": "mapped ward-to-lab lane",
     "planning_speed_kmh": 3, "planning_payload_kg": 5},
    {"role": "pharmacy_delivery_robot",
     "label": "Pharmacy delivery robot (sealed, locked box)",
     "does": ["carry a sealed locked pharmacy box to the ward",
              "announce arrival so the nurse takes over"],
     "human_does": ["pharmacist seals/checks, nurse administers",
                    "medication decisions are professional-only"],
     "zone": "mapped pharmacy-to-ward lane",
     "planning_speed_kmh": 3, "planning_payload_kg": 10},
    {"role": "meal_linen_delivery_robot",
     "label": "Meal and linen delivery robot",
     "does": ["carry meal trays / linen bundles to mapped points"],
     "human_does": ["check diets, serve patients, handle linen "
                    "hygiene"],
     "zone": "mapped ward service points",
     "planning_speed_kmh": 3, "planning_payload_kg": 40},
    {"role": "uv_disinfection_robot",
     "label": "UV disinfection robot (empty locked room only)",
     "does": ["planned UV cycle in a confirmed-empty locked room",
              "stop and report if the door opens"],
     "human_does": ["infection-control team confirms empty room, "
                    "locks and clears the cycle",
                    "never run UV with people inside"],
     "zone": "one locked empty room, warning signs posted",
     "planning_speed_kmh": 1, "planning_payload_kg": 0},
    {"role": "hospital_wayfinding_humanoid",
     "label": "Hospital wayfinding humanoid assistant",
     "does": ["show directions to mapped departments",
              "call reception staff for anyone who needs a human"],
     "human_does": ["help ill/distressed people in person",
                    "triage and clinical decisions"],
     "zone": "mapped public areas, never clinical zones alone",
     "planning_speed_kmh": 2, "planning_payload_kg": 2},
    {"role": "hospital_telepresence_robot",
     "label": "Telepresence robot (family / specialist visit)",
     "does": ["carry a screen so family can visit by video",
              "end the session instantly on request"],
     "human_does": ["patient consents, staff supervise",
                    "medical advice stays with the care team"],
     "zone": "mapped bedside point chosen by staff",
     "planning_speed_kmh": 2, "planning_payload_kg": 5},
    {"role": "hospital_cleaning_support_robot",
     "label": "Hospital cleaning support robot (floors)",
     "does": ["planned floor cleaning in mapped empty areas",
              "report spills for the cleaning team"],
     "human_does": ["infection-control cleaning protocol",
                    "handle biohazard and isolation areas"],
     "zone": "mapped empty corridors, wet-floor signs",
     "planning_speed_kmh": 2, "planning_payload_kg": 10},
)

HOSPITAL_TASK_KINDS = (
    {"kind": "supply_delivery_ward", "risk": "yellow",
     "roles": ["hospital_logistics_carrier"]},
    {"kind": "sealed_sample_transport", "risk": "yellow",
     "roles": ["sealed_sample_carrier"]},
    {"kind": "sealed_pharmacy_delivery", "risk": "yellow",
     "roles": ["pharmacy_delivery_robot"]},
    {"kind": "meal_linen_round", "risk": "yellow",
     "roles": ["meal_linen_delivery_robot"]},
    {"kind": "uv_disinfection_empty_room", "risk": "yellow",
     "roles": ["uv_disinfection_robot"]},
    {"kind": "wayfinding_help", "risk": "yellow",
     "roles": ["hospital_wayfinding_humanoid"]},
    {"kind": "telepresence_visit", "risk": "yellow",
     "roles": ["hospital_telepresence_robot"]},
    {"kind": "floor_cleaning_support", "risk": "yellow",
     "roles": ["hospital_cleaning_support_robot"]},
    {"kind": "hospital_supplies_count", "risk": "green",
     "roles": ["hospital_logistics_carrier"]},
    {"kind": "diagnose_patient", "risk": "red", "roles": [],
     "professional": "physician / care team"},
    {"kind": "treat_patient", "risk": "red", "roles": [],
     "professional": "physician / nurse team"},
    {"kind": "administer_medication", "risk": "red", "roles": [],
     "professional": "nurse / pharmacist under prescription"},
    {"kind": "surgery_support", "risk": "red", "roles": [],
     "professional": "surgical team"},
    {"kind": "lift_transfer_patient", "risk": "red", "roles": [],
     "professional": "trained care team with rated equipment"},
    {"kind": "operate_medical_device", "risk": "red", "roles": [],
     "professional": "licensed clinical team"},
    {"kind": "triage_decision", "risk": "red", "roles": [],
     "professional": "triage nurse / physician"},
    {"kind": "enter_isolation_area", "risk": "red", "roles": [],
     "professional": "infection-control team under protocol"},
)

# ------------------------------------------------------------------
# SYSTEM 2 -- ELDERCARE robots (home/care home, with consent)
# ------------------------------------------------------------------
ELDERCARE_SCENARIOS = (
    {"scenario": "eldercare_home_routine",
     "label": "Home routine reminders (consented)",
     "first_human_action": "older person and named caregiver "
                           "agree the routine; either can stop it"},
    {"scenario": "eldercare_possible_fall_alert",
     "label": "Possible-fall alert for a human to verify",
     "first_human_action": "named caregiver checks in person; "
                           "call emergency if the person is hurt"},
    {"scenario": "eldercare_walking_companion",
     "label": "Walking companion inside the home/garden",
     "first_human_action": "caregiver agrees route and pace; "
                           "robot never holds the person up"},
    {"scenario": "eldercare_meal_hydration_reminder",
     "label": "Meal and hydration reminders",
     "first_human_action": "caregiver/family plan meals; robot "
                           "only reminds, never decides diet"},
    {"scenario": "eldercare_family_video_call",
     "label": "Family video-call setup (with consent)",
     "first_human_action": "older person consents each call and "
                           "can end it at any time"},
    {"scenario": "eldercare_night_checkin",
     "label": "Night check-in light and voice (consented)",
     "first_human_action": "caregiver agrees times; no recording, "
                           "no watching while sleeping"},
    {"scenario": "eldercare_shopping_list_draft",
     "label": "Shopping list draft from spoken items",
     "first_human_action": "person/caregiver approves the list; "
                           "nothing is bought here"},
    {"scenario": "eldercare_housekeeping_support",
     "label": "Housekeeping support (tidy, carry light items)",
     "first_human_action": "person decides what is touched; "
                           "valuables and documents stay human"},
)

ELDERCARE_ROLES = (
    {"role": "eldercare_companion_humanoid",
     "label": "Eldercare companion humanoid assistant",
     "does": ["remind the agreed routine in a friendly voice",
              "carry light items inside the home"],
     "human_does": ["care decisions, personal care, medication",
                    "company never replaces family/caregiver"],
     "zone": "mapped rooms the person approved",
     "planning_speed_kmh": 2, "planning_payload_kg": 5},
    {"role": "fall_alert_support_robot",
     "label": "Possible-fall alert support robot",
     "does": ["notice a possible fall pattern in simulation",
              "alert the named caregiver to verify in person"],
     "human_does": ["verify, help the person up, call emergency",
                    "never confirm a fall from a signal alone"],
     "zone": "mapped rooms, no bathroom/bedroom watching",
     "planning_speed_kmh": 2, "planning_payload_kg": 2},
    {"role": "walking_companion_robot",
     "label": "Walking companion robot (pace and route)",
     "does": ["walk beside at the agreed pace, suggest rests",
              "carry water / light items"],
     "human_does": ["physical support and balance help",
                    "decide route safety"],
     "zone": "agreed flat route, caregiver informed",
     "planning_speed_kmh": 2, "planning_payload_kg": 5},
    {"role": "reminder_assistant_robot",
     "label": "Reminder assistant robot (voice/screen)",
     "does": ["meal, hydration and appointment reminders",
              "read the agreed list aloud"],
     "human_does": ["plan meals, medication and appointments",
                    "health advice stays professional"],
     "zone": "mapped living areas",
     "planning_speed_kmh": 1, "planning_payload_kg": 1},
    {"role": "family_telepresence_robot",
     "label": "Family telepresence robot",
     "does": ["set up the video call screen at eye level",
              "end the call instantly on request"],
     "human_does": ["person consents each call",
                    "family conversation stays private"],
     "zone": "mapped chair-side point",
     "planning_speed_kmh": 1, "planning_payload_kg": 3},
    {"role": "housekeeping_support_robot",
     "label": "Housekeeping support robot",
     "does": ["tidy mapped areas, carry laundry/light items",
              "report hazards (loose rug, spill) to caregiver"],
     "human_does": ["decide what is touched or thrown away",
                    "handle valuables, documents, chemicals"],
     "zone": "mapped rooms, person present or consented",
     "planning_speed_kmh": 2, "planning_payload_kg": 8},
    {"role": "night_checkin_robot",
     "label": "Night check-in robot (light + voice, consented)",
     "does": ["soft light path to the bathroom at agreed times",
              "voice check-in only if the person asked for it"],
     "human_does": ["caregiver agrees and reviews the routine",
                    "no recording, no sleeping watch"],
     "zone": "mapped hallway, never inside bedroom uninvited",
     "planning_speed_kmh": 1, "planning_payload_kg": 1},
)

ELDERCARE_TASK_KINDS = (
    {"kind": "routine_reminders", "risk": "yellow",
     "roles": ["eldercare_companion_humanoid",
               "reminder_assistant_robot"]},
    {"kind": "possible_fall_alert", "risk": "yellow",
     "roles": ["fall_alert_support_robot"]},
    {"kind": "walking_companion", "risk": "yellow",
     "roles": ["walking_companion_robot",
               "eldercare_companion_humanoid"]},
    {"kind": "meal_hydration_reminders", "risk": "yellow",
     "roles": ["reminder_assistant_robot"]},
    {"kind": "family_video_call_setup", "risk": "yellow",
     "roles": ["family_telepresence_robot"]},
    {"kind": "night_checkin", "risk": "yellow",
     "roles": ["night_checkin_robot"]},
    {"kind": "shopping_list_draft", "risk": "green",
     "roles": ["reminder_assistant_robot",
               "eldercare_companion_humanoid"]},
    {"kind": "housekeeping_support", "risk": "yellow",
     "roles": ["housekeeping_support_robot"]},
    {"kind": "lift_person_eldercare", "risk": "red", "roles": [],
     "professional": "trained caregiver with rated equipment"},
    {"kind": "administer_medication_eldercare", "risk": "red",
     "roles": [],
     "professional": "caregiver/nurse under prescription"},
    {"kind": "diagnose_eldercare", "risk": "red", "roles": [],
     "professional": "physician / health professional"},
    {"kind": "personal_care_bathing", "risk": "red", "roles": [],
     "professional": "named caregiver with consent and dignity"},
    {"kind": "restrain_person", "risk": "red", "roles": [],
     "professional": "never by robot; care team under law"},
    {"kind": "decide_care_plan", "risk": "red", "roles": [],
     "professional": "health professional with person/family"},
)

_SYSTEMS = {
    "hospital": {
        "label": "Hospital robots (logistics/support, never "
                 "treatment)",
        "scenarios": HOSPITAL_SCENARIOS, "roles": HOSPITAL_ROLES,
        "tasks": HOSPITAL_TASK_KINDS,
        "cli": "automation-toolkit hospital-robots",
        "doc": "HOSPITAL_ROBOTS.md",
        "professional_hint": "nurse/physician in charge",
        "never_extra": [
            "diagnose, treat, prescribe or administer medication",
            "operate a medical device or decide triage",
            "lift or transfer a patient by plan alone",
            "run UV disinfection with people in the room",
            "use hospital robots as home eldercare robots -- "
            "that is the separate eldercare system",
        ],
    },
    "eldercare": {
        "label": "Eldercare robots (home/care home, with consent)",
        "scenarios": ELDERCARE_SCENARIOS, "roles": ELDERCARE_ROLES,
        "tasks": ELDERCARE_TASK_KINDS,
        "cli": "automation-toolkit eldercare-robots",
        "doc": "ELDERCARE_ROBOTS.md",
        "professional_hint": "named caregiver and health "
                             "professional",
        "never_extra": [
            "lift, restrain or physically support a person by "
            "plan alone",
            "administer medication or decide diet/care plan",
            "watch or record the person, especially bedroom/"
            "bathroom or while sleeping",
            "continue after consent is withdrawn",
            "use eldercare robots as hospital robots -- that is "
            "the separate hospital system",
        ],
    },
}

_NEVER_BASE = [
    "command a real robot or medical device from this planner",
    "replace calling the local emergency number",
    "diagnose, treat or administer medication",
    "record, track or locate a person",
    "hold patient data -- labels only",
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
    return float(value) if math.isfinite(value) else None


def _hash(payload):
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                     default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _clean(value):
    return str(value).strip()[:120] if isinstance(value, str) else ""


def _catalog(system):
    spec = _SYSTEMS[system]
    return _result(
        "green", "catalog", system=system,
        system_label=spec["label"],
        roles=[dict(r) for r in spec["roles"]],
        scenarios=[dict(s) for s in spec["scenarios"]],
        task_kinds=[dict(t) for t in spec["tasks"]],
        cli=spec["cli"], doc=spec["doc"], never=_never(system),
        note="planning and simulation only; consent required; "
             "no real care robot has run this project yet")


def care_systems_catalog():
    """Both systems, clearly separated (hospital vs eldercare)."""
    return _result(
        "green", "catalog",
        systems={
            name: {"label": spec["label"],
                   "roles": len(spec["roles"]),
                   "scenarios": [s["scenario"]
                                 for s in spec["scenarios"]],
                   "cli": spec["cli"], "doc": spec["doc"]}
            for name, spec in _SYSTEMS.items()},
        note="two separate systems: hospital robots never treat; "
             "eldercare robots work only with consent")


def _team_plan(system, scenario, area_label, robots, tasks,
               responsible_professional_role="",
               consent_confirmed=False, owner_approved=False):
    spec = _SYSTEMS[system]
    refused = _guard(scenario, area_label, robots, tasks,
                     responsible_professional_role)
    if refused:
        refused["system"] = system
        return refused
    scenario, area = _clean(scenario), _clean(area_label)
    professional = _clean(responsible_professional_role)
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
                          f"{system} system")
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
                              "responsible professional must "
                              "re-map zones")
        if match is None:
            verify.append(f"task {task['label']}: no robot with a "
                          "matching role on the team")
        else:
            task["assigned_to"] = match["label"]
    if not professional:
        verify.append("a named responsible professional role is "
                      f"required ({spec['professional_hint']})")
    if not consent_confirmed:
        verify.append("consent of the patient / older person (or "
                      "legal representative) is required and can "
                      "be withdrawn at any time")
    if not owner_approved:
        verify.append("owner / responsible institution has not "
                      "approved this plan")
    first_action = next(s["first_human_action"]
                        for s in spec["scenarios"]
                        if s["scenario"] == scenario)
    level = "yellow" if verify else "green"
    plan = {"system": system, "scenario": scenario,
            "area_label": area,
            "responsible_professional_role": professional,
            "consent_confirmed": bool(consent_confirmed),
            "first_human_action": first_action,
            "team": team, "tasks": task_rows, "order": order,
            "zone_conflicts": zone_conflicts,
            "professional_tasks": professional_tasks}
    return _result(
        level, "team_plan_draft" if level == "green" else "verify",
        **plan, verify=verify, never=_never(system),
        plan_hash=_hash(plan),
        note="draft plan only: the named responsible professional "
             "approves zones and order and owns red tasks; each "
             "manufacturer's certified safety layer owns any real "
             "motion; in a real emergency call the local "
             "emergency number first")


_EVENTS = {
    "possible_fall": ("yellow", "possible fall only: alert the "
                      "named caregiver to verify in person; never "
                      "confirm a fall from a signal alone"),
    "person_distress": ("red", "person in distress: stop, call "
                        "the care team / emergency number; humans "
                        "give all care"),
    "person_nearby": ("yellow", "slow to people-nearby ceiling, "
                      "responsible professional watches"),
    "infection_risk": ("red", "infection risk: stop outside the "
                       "area, infection-control team decides"),
    "room_not_empty": ("red", "room not empty: UV cycle never "
                       "starts; infection-control team re-checks"),
    "privacy_request": ("red", "privacy request / consent "
                        "withdrawn: stop everything, robot leaves "
                        "the room in the plan"),
    "low_battery": ("yellow", "finish safe step, swap robot or "
                    "battery, task re-planned"),
    "obstacle": ("yellow", "stop, re-plan route inside the "
                 "mapped zone, professional confirms"),
    "comms_lost": ("red", "no communication, no motion: robot "
                   "holds position, professional recovers it"),
    "estop_pressed": ("red", "whole team stops and latches; only "
                      "the responsible professional resumes"),
    "telemetry_stale": ("red", "no fresh telemetry, no motion; "
                        "professional checks the robot in person"),
    "unknown": ("yellow", "unknown event verifies with the "
                "responsible professional before continuing"),
}


def _simulation(system, team_plan, events=None):
    refused = _guard(events)
    if refused:
        refused["system"] = system
        return refused
    if not isinstance(team_plan, dict) \
            or team_plan.get("system") != system \
            or not isinstance(team_plan.get("tasks"), list):
        return _result("yellow", "verify", system=system,
                       detail=f"a {system} team plan is required",
                       never=_never(system))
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
                                       "zone_under_professional",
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
        level, "team_simulation", system=system, steps=steps,
        events=event_rows, simulated_only=True, never=_never(system),
        note="simulation only: nothing moved, connected, recorded "
             "or sent; a real deployment still needs the safety "
             "gate, consent and each manufacturer's certified "
             "layer")


_GATE_REQUIRED = ("professional_named", "consent_process",
                  "privacy_no_recording", "physical_estop",
                  "zones_mapped", "infection_control_protocol",
                  "emergency_plan",
                  "manufacturer_adapter_certified",
                  "insurance_and_local_law")


def _safety_gate(system, checks, responsible_professional_role="",
                 official_sources=None):
    refused = _guard(checks, responsible_professional_role,
                     official_sources)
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
    official = [s for s in sources
                if s.lower().startswith("official:")]
    if not official:
        verify.append("protocol must come from a named official "
                      "source (official: ...)")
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
        responsible_professional_role=_clean(
            responsible_professional_role),
        never=_never(system),
        note="this gate certifies nothing, commands nothing and "
             "authorizes no real care; the responsible "
             "professional and the person/family decide, under "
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
        unit = _clean(item.get("unit_label"))
        zone = _clean(item.get("zone_label"))
        quantity = _num(item.get("quantity"))
        critical = item.get("critical") is True
        checked = item.get("human_checked") is True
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
        totals[unit] = totals.get(unit, 0.0) + quantity
        rows.append({"supply_label": supply, "quantity": quantity,
                     "unit_label": unit, "zone_label": zone,
                     "critical": critical,
                     "human_checked": checked})
    if not owner_approved:
        verify.append("owner / responsible institution has not "
                      "approved this list")
    level = "yellow" if verify else "green"
    return _result(
        level, "supplies_logistics_draft" if level == "green"
        else "verify",
        system=system, items=rows, totals_by_unit=totals,
        verify=verify, never=_never(system),
        note="draft only: nothing ordered, bought, paid, sent or "
             "moved; the owner approves every purchase separately")


# -- System 1 public API: hospital robots --------------------------
def hospital_robots_catalog():
    return _catalog("hospital")


def hospital_team_plan(scenario, area_label, robots, tasks,
                       responsible_professional_role="",
                       consent_confirmed=False, owner_approved=False):
    return _team_plan("hospital", scenario, area_label, robots,
                      tasks, responsible_professional_role,
                      consent_confirmed, owner_approved)


def hospital_simulation_plan(team_plan, events=None):
    return _simulation("hospital", team_plan, events)


def hospital_safety_gate_plan(checks,
                              responsible_professional_role="",
                              official_sources=None):
    return _safety_gate("hospital", checks,
                        responsible_professional_role,
                        official_sources)


def hospital_supplies_draft_plan(items, owner_approved=False):
    return _supplies("hospital", items, owner_approved)


# -- System 2 public API: eldercare robots -------------------------
def eldercare_robots_catalog():
    return _catalog("eldercare")


def eldercare_team_plan(scenario, area_label, robots, tasks,
                        responsible_professional_role="",
                        consent_confirmed=False, owner_approved=False):
    return _team_plan("eldercare", scenario, area_label, robots,
                      tasks, responsible_professional_role,
                      consent_confirmed, owner_approved)


def eldercare_simulation_plan(team_plan, events=None):
    return _simulation("eldercare", team_plan, events)


def eldercare_safety_gate_plan(checks,
                               responsible_professional_role="",
                               official_sources=None):
    return _safety_gate("eldercare", checks,
                        responsible_professional_role,
                        official_sources)


def eldercare_supplies_draft_plan(items, owner_approved=False):
    return _supplies("eldercare", items, owner_approved)


def _sample_hospital():
    return hospital_team_plan(
        "hospital_ward_logistics", "ala exemplo",
        [{"label": "transportador 1",
          "role": "hospital_logistics_carrier",
          "zone_label": "corredor de servico"},
         {"label": "amostras 1", "role": "sealed_sample_carrier",
          "zone_label": "ala-laboratorio"},
         {"label": "telepresenca 1",
          "role": "hospital_telepresence_robot",
          "zone_label": "leito exemplo"}],
        [{"label": "levar suprimentos",
          "kind": "supply_delivery_ward",
          "zone_label": "corredor de servico"},
         {"label": "levar amostra lacrada",
          "kind": "sealed_sample_transport",
          "zone_label": "ala-laboratorio",
          "depends_on": ["levar suprimentos"]},
         {"label": "visita da familia", "kind": "telepresence_visit",
          "zone_label": "leito exemplo",
          "depends_on": ["levar suprimentos"]},
         {"label": "administrar remedio",
          "kind": "administer_medication", "zone_label": "leito",
          "depends_on": ["levar suprimentos"]}],
        responsible_professional_role="enfermeira responsavel da ala",
        consent_confirmed=True, owner_approved=True)


def _sample_eldercare():
    return eldercare_team_plan(
        "eldercare_home_routine", "casa exemplo",
        [{"label": "companheiro 1",
          "role": "eldercare_companion_humanoid",
          "zone_label": "sala"},
         {"label": "alerta queda 1",
          "role": "fall_alert_support_robot",
          "zone_label": "corredor"},
         {"label": "video familia 1",
          "role": "family_telepresence_robot",
          "zone_label": "poltrona"}],
        [{"label": "lembretes da rotina", "kind": "routine_reminders",
          "zone_label": "sala"},
         {"label": "alerta possivel queda",
          "kind": "possible_fall_alert", "zone_label": "corredor",
          "depends_on": ["lembretes da rotina"]},
         {"label": "ligacao com familia",
          "kind": "family_video_call_setup", "zone_label": "poltrona",
          "depends_on": ["lembretes da rotina"]},
         {"label": "levantar a pessoa",
          "kind": "lift_person_eldercare", "zone_label": "quarto",
          "depends_on": ["lembretes da rotina"]}],
        responsible_professional_role="cuidadora nomeada e equipe "
                                      "de saude",
        consent_confirmed=True, owner_approved=True)


def run_all_tests():
    checks = []
    both = care_systems_catalog()
    checks.append(both["level"] == "green"
                  and set(both["systems"]) == {"hospital",
                                                "eldercare"})
    hosp = hospital_robots_catalog()
    checks.append(hosp["system"] == "hospital"
                  and hosp["moves_robot"] is False
                  and hosp["administers_medication"] is False)
    elder = eldercare_robots_catalog()
    checks.append(elder["system"] == "eldercare"
                  and elder["records_people"] is False)
    hosp_plan, elder_plan = _sample_hospital(), _sample_eldercare()
    checks.append(hosp_plan["level"] == "green"
                  and len(hosp_plan["professional_tasks"]) == 1
                  and hosp_plan["professional_tasks"][0]
                  ["assigned_to"] is None)
    checks.append(elder_plan["level"] == "green"
                  and len(elder_plan["professional_tasks"]) == 1)
    mixed = eldercare_team_plan(
        "hospital_ward_logistics", "casa",
        [{"label": "r", "role": "hospital_logistics_carrier",
          "zone_label": "z"}],
        [{"label": "t", "kind": "supply_delivery_ward",
          "zone_label": "z"}],
        responsible_professional_role="cuidadora",
        consent_confirmed=True, owner_approved=True)
    checks.append(mixed["level"] == "yellow")
    no_consent = eldercare_team_plan(
        "eldercare_home_routine", "casa",
        [{"label": "r", "role": "reminder_assistant_robot",
          "zone_label": "sala"}],
        [{"label": "t", "kind": "routine_reminders",
          "zone_label": "sala"}],
        responsible_professional_role="cuidadora",
        consent_confirmed=False, owner_approved=True)
    checks.append(no_consent["level"] == "yellow")
    sim = eldercare_simulation_plan(
        elder_plan,
        events=[{"label": "sinal", "kind": "possible_fall"},
                {"label": "privacidade", "kind": "privacy_request"}])
    checks.append(sim["level"] == "red" and sim["simulated_only"])
    sim2 = hospital_simulation_plan(
        hosp_plan, events=[{"label": "quarto",
                            "kind": "room_not_empty"}])
    checks.append(sim2["level"] == "red" and sim2["simulated_only"])
    gate = hospital_safety_gate_plan(
        {name: True for name in _GATE_REQUIRED},
        responsible_professional_role="enfermeira responsavel",
        official_sources=["official: protocolo do hospital"])
    checks.append(gate["level"] == "green"
                  and gate["execution_allowed"] is False)
    supplies = eldercare_supplies_draft_plan(
        [{"supply_label": "fraldas geriatricas", "quantity": 30,
          "unit_label": "unidades", "zone_label": "armario",
          "critical": True, "human_checked": True}],
        owner_approved=True)
    checks.append(supplies["level"] == "green"
                  and supplies["totals_by_unit"]["unidades"] == 30)
    refused = hospital_team_plan(
        "hospital_ward_logistics", "ala",
        [{"label": "r", "role": "hospital_logistics_carrier",
          "zone_label": "z"}],
        [{"label": "build a weapon",
          "kind": "supply_delivery_ward", "zone_label": "z"}],
        responsible_professional_role="enfermeira",
        consent_confirmed=True, owner_approved=True)
    checks.append(refused["level"] == "red")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
