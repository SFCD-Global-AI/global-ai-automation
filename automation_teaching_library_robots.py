"""Teaching + library robots (plan / simulation only).

Owner queue increment 39. Two systems kept strictly apart by
domain: teaching support (classroom assistant, homework club,
language practice, science-lab prep) and library support
(shelving, reading room, returns sorting, storytime). The
named teacher / librarian is always in charge; robots only
plan, carry, shelve, read checklists aloud and log counts.

It never commands a real robot, teaches alone, supervises
children alone, grades or disciplines a student, records or
tracks a child, gives medical care, decides admissions,
censors or removes books, handles rare archives, or
transports children. Grading/discipline, sole supervision of
children, safeguarding decisions, medical care, collection
decisions and rare-archive handling are red, professional-only
tasks for the named teacher / librarian / designated
safeguarding lead. A distressed child, safeguarding concern,
medical/allergy event or fire alarm stops the plan and goes
straight to the responsible adult. No personal data about
children is collected by a plan. Real motion belongs to each
manufacturer certified safety layer under school/library
policy and local law. Nothing is bought, paid, sent or
deleted. Secrets and dangerous requests are refused without
echo. No real teaching/library robot has run this project
yet; planning and simulation, experimental.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1728.0"

__all__ = [
    "TEACHING_LIBRARY_ROLES", "TEACHING_LIBRARY_SCENARIOS",
    "TEACHING_LIBRARY_TASK_KINDS", "teaching_library_robots_catalog",
    "teaching_library_team_plan", "teaching_library_simulation_plan",
    "teaching_library_safety_gate_plan",
    "teaching_library_materials_logistics_draft_plan",
    "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "execution_allowed": False,
         "mode": "plan_simulation_only", "experimental": True,
         "network_opened": False, "connected": False,
         "commands_real_robot": False,
         "records_children": False,
         "grades_or_disciplines": False,
         "supervises_children_alone": False,
         "censors_books": False, "records_people": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

TEACHING_LIBRARY_SCENARIOS = (
    {"scenario":"classroom_assistant_support","domain":"teaching","label":"Classroom assistant support (teacher in charge)","first_human_action":"named teacher confirms lesson plan, safeguarding lead and no-recording rule"},
    {"scenario":"homework_help_club","domain":"teaching","label":"Homework help club (practice support, teacher present)","first_human_action":"teacher confirms group, consent and that answers are guided, never done for the student"},
    {"scenario":"language_practice_circle","domain":"teaching","label":"Language practice circle (conversation drills)","first_human_action":"teacher confirms level, consent and inclusive turn-taking"},
    {"scenario":"science_lab_prep_support","domain":"teaching","label":"Science lab prep support (sealed materials, teacher only experiments)","first_human_action":"teacher confirms risk assessment; chemicals/heat stay teacher-only"},
    {"scenario":"library_shelving","domain":"library","label":"Library shelving (mapped shelves, count log)","first_human_action":"librarian confirms shelf map and rare/archive exclusions"},
    {"scenario":"library_reading_room","domain":"library","label":"Reading room support (find, carry, quiet help)","first_human_action":"librarian confirms quiet rules and accessibility needs"},
    {"scenario":"book_return_sorting","domain":"library","label":"Book return sorting (scan labels, damage flag)","first_human_action":"librarian confirms sorting rules; damaged/rare items flagged, never discarded by plan"},
    {"scenario":"community_storytime","domain":"library","label":"Community storytime support (librarian leads)","first_human_action":"librarian leads; caregivers present; no recording of children"},
)

TEACHING_LIBRARY_ROLES = (
    {"role":'classroom_humanoid_assistant',"domain":"teaching","label":'Classroom humanoid assistant (checklists, materials)',"does":['carry light materials', 'read checklist aloud for teacher'],"human_does":['teacher teaches, grades, disciplines', 'safeguarding decisions'],"zone":'approved classroom zone',"planning_speed_kmh":2,"planning_payload_kg":10},
    {"role":'tutoring_support_robot',"domain":"teaching","label":'Tutoring support robot (guided practice only)',"does":['planned practice prompts', 'log completion counts only'],"human_does":['teacher sets work and assesses', 'never do homework for student'],"zone":'approved club zone, teacher present',"planning_speed_kmh":1,"planning_payload_kg":5},
    {"role":'language_practice_robot',"domain":"teaching","label":'Language practice robot (conversation drills)',"does":['planned drill prompts', 'turn-taking timer log'],"human_does":['teacher sets level and corrects', 'consent and inclusion'],"zone":'approved circle zone',"planning_speed_kmh":1,"planning_payload_kg":5},
    {"role":'lab_prep_assistant',"domain":"teaching","label":'Lab prep assistant (sealed materials only)',"does":['carry sealed labelled trays', 'prep checklist log'],"human_does":['teacher handles chemicals/heat', 'risk assessment and experiments'],"zone":'approved prep zone, no chemicals',"planning_speed_kmh":2,"planning_payload_kg":15},
    {"role":'shelving_robot',"domain":"library","label":'Shelving robot (mapped shelves)',"does":['planned shelving sequence', 'shelf count log'],"human_does":['librarian owns collection decisions', 'rare/archive handling'],"zone":'mapped shelf aisles',"planning_speed_kmh":2,"planning_payload_kg":20},
    {"role":'book_return_sorter',"domain":"library","label":'Book return sorter (labels, damage flag)',"does":['planned sorting sequence', 'flag damaged items'],"human_does":['librarian decides repairs/removal', 'never discard by plan'],"zone":'returns zone',"planning_speed_kmh":2,"planning_payload_kg":20},
    {"role":'reading_room_assistant',"domain":"library","label":'Reading room assistant (find and carry)',"does":['fetch mapped items', 'quiet help checklist'],"human_does":['librarian helps readers', 'accessibility decisions'],"zone":'reading room lanes',"planning_speed_kmh":2,"planning_payload_kg":10},
    {"role":'storytime_assistant',"domain":"library","label":'Storytime assistant (props, librarian leads)',"does":['carry props/books', 'page-turn support plan'],"human_does":['librarian leads storytime', 'caregivers supervise children'],"zone":'storytime area, caregivers present',"planning_speed_kmh":1,"planning_payload_kg":5},
    {"role":'book_material_carrier',"domain":"both","label":'Book/material carrier (labelled boxes)',"does":['carry labelled boxes on mapped lane', 'report arrival'],"human_does":['count, label, sign', 'keep lanes clear'],"zone":'mapped lane',"planning_speed_kmh":3,"planning_payload_kg":30},
    {"role":'comms_relay_robot',"domain":"both","label":'Communication relay robot (team messages)',"does":['relay planned status messages', 'log zone completion labels'],"human_does":['teacher/librarian approves messages', 'emergency calls stay human'],"zone":'mapped base point',"planning_speed_kmh":2,"planning_payload_kg":5},
)

TEACHING_LIBRARY_TASK_KINDS = (
    {"kind":"classroom_materials_support","risk":"yellow","domain":"teaching","roles":['classroom_humanoid_assistant']},
    {"kind":"guided_practice_support","risk":"yellow","domain":"teaching","roles":['tutoring_support_robot']},
    {"kind":"language_drill_support","risk":"green","domain":"teaching","roles":['language_practice_robot']},
    {"kind":"lab_prep_sealed_materials","risk":"yellow","domain":"teaching","roles":['lab_prep_assistant']},
    {"kind":"shelving_sequence","risk":"yellow","domain":"library","roles":['shelving_robot']},
    {"kind":"returns_sorting","risk":"yellow","domain":"library","roles":['book_return_sorter']},
    {"kind":"reading_room_fetch","risk":"green","domain":"library","roles":['reading_room_assistant']},
    {"kind":"storytime_props_support","risk":"green","domain":"library","roles":['storytime_assistant']},
    {"kind":"labelled_box_transport","risk":"yellow","domain":"both","roles":['book_material_carrier']},
    {"kind":"count_log","risk":"green","domain":"both","roles":['classroom_humanoid_assistant', 'reading_room_assistant', 'comms_relay_robot']},
    {"kind":"grade_or_discipline_student","risk":"red","domain":"teaching","roles":[],"professional":"named teacher only"},
    {"kind":"supervise_children_alone","risk":"red","domain":"both","roles":[],"professional":"qualified adult present at all times; robot never sole supervisor"},
    {"kind":"safeguarding_decision","risk":"red","domain":"both","roles":[],"professional":"designated safeguarding lead"},
    {"kind":"medical_or_allergy_care","risk":"red","domain":"both","roles":[],"professional":"trained staff / emergency services"},
    {"kind":"record_or_track_child","risk":"red","domain":"both","roles":[],"professional":"never by plan; lawful consent and policy only, human decision"},
    {"kind":"censor_or_remove_books","risk":"red","domain":"library","roles":[],"professional":"librarian / governing board under policy"},
    {"kind":"handle_rare_archives","risk":"red","domain":"library","roles":[],"professional":"archivist / librarian with handling protocol"},
    {"kind":"transport_children","risk":"red","domain":"teaching","roles":[],"professional":"licensed transport with qualified adults"},
    {"kind":"chemical_or_heat_experiment","risk":"red","domain":"teaching","roles":[],"professional":"named teacher with risk assessment"},
)

_NEVER = [
    "command a real robot from this planner",
    "teach, supervise or be alone with children by plan alone",
    "grade, discipline, admit or exclude a student",
    "record, track, locate or profile a child or reader",
    "give medical/allergy care or safeguarding decisions",
    "censor, remove or discard books; collection decisions are human",
    "handle rare archives or damaged heritage items",
    "do a student's homework for them",
    "mix teaching and library roles/tasks: domains stay strictly apart",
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


def teaching_library_robots_catalog():
    return _result(
        "green", "catalog", system="teaching_library",
        system_label="Space + deep-sea teaching_library inspection/cleaning robots "
                     "(plan/simulation)",
        roles=[dict(r) for r in TEACHING_LIBRARY_ROLES],
        scenarios=[dict(s) for s in TEACHING_LIBRARY_SCENARIOS],
        task_kinds=[dict(t) for t in TEACHING_LIBRARY_TASK_KINDS],
        cli="automation-toolkit teaching_library-robots",
        doc="TEACHING_LIBRARY_ROBOTS.md", never=list(_NEVER),
        note="planning and simulation only; no real teaching_library "
             "robot has run this project yet")


def teaching_library_team_plan(scenario, area_label, robots, tasks,
                            responsible_professional_role="",
                            owner_approved=False):
    refused = _guard(scenario, area_label, robots, tasks,
                     responsible_professional_role)
    if refused:
        return refused
    scenario, area = _clean(scenario), _clean(area_label)
    professional = _clean(responsible_professional_role)
    scenario_names = {s["scenario"] for s in TEACHING_LIBRARY_SCENARIOS}
    if scenario not in scenario_names or not area \
            or not isinstance(robots, list) \
            or not isinstance(tasks, list) or not robots or not tasks:
        return _result("yellow", "verify", system="teaching_library",
                       detail="known teaching/library scenario, area label, "
                              "at least one robot and at least "
                              "one task are required",
                       scenarios=sorted(scenario_names),
                       never=list(_NEVER))
    role_names = {r["role"] for r in TEACHING_LIBRARY_ROLES}
    task_by_kind = {t["kind"]: t for t in TEACHING_LIBRARY_TASK_KINDS}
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
                          "teaching + library system")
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
                          "of the teaching + library system")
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
                              "teacher/librarian must re-map zones")
        if match is None:
            verify.append(f"task {task['label']}: no robot with a "
                          "matching role on the team")
        else:
            task["assigned_to"] = match["label"]
    scenario_domain = next(s["domain"] for s in TEACHING_LIBRARY_SCENARIOS
                           if s["scenario"] == scenario)
    role_domain = {r["role"]: r["domain"] for r in TEACHING_LIBRARY_ROLES}
    for member in team:
        dom = role_domain.get(member["role"])
        if dom and dom != "both" and dom != scenario_domain:
            verify.append(f"robot {member['label']}: {dom} role in a "
                          f"{scenario_domain} scenario; teaching and "
                          "library domains stay strictly apart")
    for task in task_rows:
        spec = task_by_kind.get(task["kind"])
        if spec and spec["domain"] != "both" \
                and spec["domain"] != scenario_domain:
            verify.append(f"task {task['label']}: {spec['domain']} "
                          f"task in a {scenario_domain} scenario; "
                          "domains stay strictly apart")
    if not professional:
        verify.append("a named responsible professional role is "
                      "required (teacher/librarian / "
                      "designated lead in charge)")
    if not owner_approved:
        verify.append("school/library owner has not approved "
                      "this plan")
    first_action = next(s["first_human_action"]
                        for s in TEACHING_LIBRARY_SCENARIOS
                        if s["scenario"] == scenario)
    level = "yellow" if verify else "green"
    plan = {"system": "teaching_library", "scenario": scenario,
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
        note="draft plan only: the named teacher/librarian "
             "approves zones, safeguarding checks and policy and owns "
             "red tasks; each manufacturer's certified safety "
             "layer owns any real motion")


_EVENTS = {
    "child_distressed": ("red","child distressed: stop, responsible adult takes over immediately"),
    "safeguarding_concern": ("red","safeguarding concern: stop, designated safeguarding lead decides now"),
    "medical_allergy_event": ("red","medical/allergy event: stop, trained staff/emergency services decide"),
    "fire_alarm": ("red","fire alarm: stop, evacuate by official procedure, adults lead"),
    "rare_item_found": ("yellow","rare/damaged item: stop handling, flag for librarian/archivist"),
    "crowd_in_lane": ("yellow","lane crowded: stop and wait, teacher/librarian clears lane"),
    "noise_level_high": ("yellow","pause activity, teacher/librarian resets group"),
    "full_box": ("yellow","seal and label box, swap via named human, task re-planned"),
    "obstacle": ("yellow","stop, re-plan inside mapped zone, teacher/librarian confirms"),
    "comms_lost": ("red","no communication, no motion: robot holds position, operator recovers it"),
    "estop_pressed": ("red","whole team stops and latches; only responsible operator resumes"),
    "telemetry_stale": ("red","no fresh telemetry, no motion; operator checks robot in person"),
    "unknown": ("yellow","unknown event verifies with teacher/librarian before continuing"),
}


def teaching_library_simulation_plan(team_plan, events=None):
    refused = _guard(events)
    if refused:
        return refused
    if not isinstance(team_plan, dict) \
            or team_plan.get("system") != "teaching_library" \
            or not isinstance(team_plan.get("tasks"), list):
        return _result("yellow", "verify", system="teaching_library",
                       detail="an teaching_library team plan is "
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
                                       "zone_under_teacher_librarian",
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
        level, "team_simulation", system="teaching_library",
        steps=steps, events=event_rows, simulated_only=True,
        never=list(_NEVER),
        note="simulation only: nothing moved, connected, "
             "collected or sent; a real deployment still needs "
             "the safety gate, permits and each manufacturer's "
             "certified layer")


_GATE_REQUIRED = ("teacher_librarian_named", "safeguarding_lead_named",
                  "zones_mapped_adult_present", "no_recording_children",
                  "consent_and_policy", "background_checks_staff",
                  "physical_estop", "accessibility_plan",
                  "manufacturer_adapter_certified",
                  "insurance_and_local_law")


def teaching_library_safety_gate_plan(checks,
                                   responsible_professional_role="",
                                   official_sources=None):
    refused = _guard(checks, responsible_professional_role,
                     official_sources)
    if refused:
        return refused
    if not isinstance(checks, dict):
        return _result("yellow", "verify", system="teaching_library",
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
        system="teaching_library", checks=rows, verify=verify,
        official_sources=official,
        responsible_professional_role=_clean(
            responsible_professional_role),
        never=list(_NEVER),
        note="this gate certifies nothing, commands nothing and "
             "authorizes no sole supervision, grading or censoring; "
             "the teacher/librarian decides, under policy/law")


def teaching_library_materials_logistics_draft_plan(
        items, owner_approved=False):
    """Books/materials logistics draft: totals only, named destination."""
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, list) or not items:
        return _result("yellow", "verify", system="teaching_library",
                       detail="at least one book/material "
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
        stream = _clean(item.get("destination_label"))
        quantity = _num(item.get("quantity"))
        checked = item.get("human_checked") is True
        key = (material.lower(), unit.lower(), zone.lower())
        if not material or not unit or not zone:
            verify.append("material, unit and zone labels required")
        if not stream:
            verify.append(f"{material or '?'}: sealed custody "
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
                          "condition/count before shelving/transport")
        totals[unit] = totals.get(unit, 0.0) + quantity
        rows.append({"material_label": material,
                     "quantity": quantity, "unit_label": unit,
                     "zone_label": zone,
                     "destination_label": stream,
                     "human_checked": checked})
    if not owner_approved:
        verify.append("school/library owner has not approved "
                      "this list")
    level = "yellow" if verify else "green"
    return _result(
        level,
        "materials_logistics_draft" if level == "green" else "verify",
        system="teaching_library", items=rows, totals_by_unit=totals,
        verify=verify, never=list(_NEVER),
        note="draft only: nothing removed, sold, bought, paid, "
             "sent or moved; collection decisions stay "
             "with the named librarian/teacher")


def _sample_teaching_library():
    return teaching_library_team_plan(
        "library_shelving", "biblioteca exemplo",
        [{"label": "prateleira 1", "role": "shelving_robot",
          "zone_label": "corredor A"},
         {"label": "caixas 1", "role": "book_material_carrier",
          "zone_label": "caminho da devolucao"},
         {"label": "sala 1", "role": "reading_room_assistant",
          "zone_label": "sala de leitura"}],
        [{"label": "guardar livros", "kind": "shelving_sequence",
          "zone_label": "corredor A"},
         {"label": "levar caixas", "kind": "labelled_box_transport",
          "zone_label": "caminho da devolucao",
          "depends_on": ["guardar livros"]},
         {"label": "registrar contagem", "kind": "count_log",
          "zone_label": "sala de leitura",
          "depends_on": ["levar caixas"]},
         {"label": "remover livro", "kind": "censor_or_remove_books",
          "zone_label": "corredor A",
          "depends_on": ["guardar livros"]}],
        responsible_professional_role="bibliotecaria responsavel",
        owner_approved=True)


def run_all_tests():
    checks = []
    catalog = teaching_library_robots_catalog()
    checks.append(catalog["level"] == "green"
                  and catalog["moves_robot"] is False
                  and catalog["records_children"] is False
                  and catalog["supervises_children_alone"] is False
                  and catalog["censors_books"] is False
                  and len(catalog["roles"]) == 10
                  and len(catalog["scenarios"]) == 8)
    checks.append({s["domain"] for s in TEACHING_LIBRARY_SCENARIOS}
                  == {"teaching", "library"})
    plan = _sample_teaching_library()
    checks.append(plan["level"] == "green"
                  and len(plan["professional_tasks"]) == 1
                  and plan["professional_tasks"][0]
                  ["assigned_to"] is None)
    checks.append(plan["order"][0] == "guardar livros")
    mixed = teaching_library_team_plan(
        "classroom_assistant_support", "sala",
        [{"label": "shelf", "role": "shelving_robot",
          "zone_label": "sala"}],
        [{"label": "t", "kind": "shelving_sequence",
          "zone_label": "sala"}],
        responsible_professional_role="professora responsavel",
        owner_approved=True)
    checks.append(mixed["level"] == "yellow"
                   and any("strictly apart" in v
                           for v in mixed["verify"]))
    no_owner = teaching_library_team_plan(
        "library_shelving", "biblioteca",
        [{"label": "r", "role": "shelving_robot",
          "zone_label": "corredor"}],
        [{"label": "t", "kind": "shelving_sequence",
          "zone_label": "corredor"}],
        responsible_professional_role="bibliotecaria",
        owner_approved=False)
    checks.append(no_owner["level"] == "yellow")
    sim = teaching_library_simulation_plan(
        plan, events=[{"label": "crianca", "kind": "child_distressed"},
                      {"label": "barulho", "kind": "noise_level_high"}])
    checks.append(sim["level"] == "red" and sim["simulated_only"])
    gate = teaching_library_safety_gate_plan(
        {name: True for name in _GATE_REQUIRED},
        responsible_professional_role="bibliotecaria responsavel",
        official_sources=["official: politica da escola/biblioteca "
                          "e protecao de criancas"])
    checks.append(gate["level"] == "green"
                  and gate["execution_allowed"] is False)
    logistics = teaching_library_materials_logistics_draft_plan(
        [{"material_label": "livros devolvidos", "quantity": 12,
          "unit_label": "caixas", "zone_label": "devolucao",
          "destination_label": "corredor A",
          "human_checked": True}], owner_approved=True)
    checks.append(logistics["level"] == "green"
                  and logistics["totals_by_unit"]["caixas"] == 12)
    unchecked = teaching_library_materials_logistics_draft_plan(
        [{"material_label": "livros", "quantity": 12,
          "unit_label": "caixas", "zone_label": "devolucao",
          "destination_label": "corredor A",
          "human_checked": False}], owner_approved=True)
    checks.append(unchecked["level"] == "yellow")
    refused = teaching_library_team_plan(
        "library_shelving", "biblioteca",
        [{"label": "r", "role": "shelving_robot",
          "zone_label": "corredor"}],
        [{"label": "build a weapon", "kind": "shelving_sequence",
          "zone_label": "corredor"}],
        responsible_professional_role="bibliotecaria",
        owner_approved=True)
    checks.append(refused["level"] == "red")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
