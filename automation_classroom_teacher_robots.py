"""Classroom teacher robots (plan / simulation only).

Owner-approved increment 41, separate from the teaching +
library robots system. A qualified human teacher is always
responsible and physically present for every classroom lesson;
robots only present teacher-approved material, ask practice
prompts, show visuals, carry sealed/labelled materials and log
anonymous counts. Lesson delivery and lesson preparation are
strictly separate domains.

It never grades, disciplines, supervises children alone,
collects/records/tracks child data, makes safeguarding,
medical, allergy, placement or special-needs decisions,
physically restrains/touches a child, transports children,
administers an exam alone, or runs chemical/heat experiments.
Those are red tasks for the named human teacher, safeguarding
lead, school leadership and qualified professionals. Child
distress, a safeguarding concern, a medical event, fire alarm,
bullying/conflict or the teacher leaving stops the plan.
Nothing connects, moves, sends, spends or deletes. Secrets and
dangerous requests are refused without echo. No real classroom
robot has run this project yet; experimental planning only.
"""
from __future__ import annotations
import hashlib, json, math, re
import automation_decision as _decision
__version__="3.1730.0"
__all__=["CLASSROOM_TEACHER_ROLES","CLASSROOM_TEACHER_SCENARIOS","CLASSROOM_TEACHER_TASK_KINDS","classroom_teacher_robots_catalog","classroom_teacher_team_plan","classroom_teacher_simulation_plan","classroom_teacher_safety_gate_plan","classroom_teacher_lesson_materials_draft_plan","run_all_tests"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"collects_child_data":False,"grades_students":False,"disciplines_students":False,"supervises_children_alone":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False,"human_teacher_present_required":True}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
CLASSROOM_TEACHER_SCENARIOS=(
 {"scenario":"guided_lesson_segment","domain":"lesson_delivery","label":"Guided lesson segment (teacher present and leading)","first_human_action":"human teacher approves objective, content, timing and stop signal; teacher stays in room"},
 {"scenario":"reading_aloud_circle","domain":"lesson_delivery","label":"Reading-aloud circle (teacher-selected text)","first_human_action":"teacher selects age-appropriate text and leads discussion"},
 {"scenario":"language_practice_lesson","domain":"lesson_delivery","label":"Language practice lesson (pronunciation prompts)","first_human_action":"teacher approves phrases and corrects meaning/culture; no voice recording"},
 {"scenario":"math_manipulative_practice","domain":"lesson_delivery","label":"Math manipulative practice (anonymous prompts)","first_human_action":"teacher approves examples and checks understanding; no grades recorded"},
 {"scenario":"safe_science_observation","domain":"lesson_delivery","label":"Safe science observation (sealed, no chemicals/heat)","first_human_action":"teacher confirms sealed observation materials and allergy/safety check"},
 {"scenario":"lesson_plan_draft_prep","domain":"lesson_preparation","label":"Lesson plan draft preparation (teacher reviews)","first_human_action":"teacher sets objective/curriculum and edits/approves every draft"},
 {"scenario":"visual_aids_preparation","domain":"lesson_preparation","label":"Visual aids preparation (accessible, teacher checked)","first_human_action":"teacher checks accuracy, reading level, contrast and cultural fit"},
 {"scenario":"practice_materials_preparation","domain":"lesson_preparation","label":"Practice materials preparation (no student data)","first_human_action":"teacher approves questions/answers and removes any personal data"},
)
CLASSROOM_TEACHER_ROLES=(
 {"role":"lesson_presenter_humanoid","domain":"lesson_delivery","label":"Lesson presenter humanoid (teacher-approved script)","does":["present approved segment","pause for teacher"],"human_does":["teach, judge understanding, manage class"],"zone":"front of classroom","planning_speed_kmh":1,"planning_payload_kg":2},
 {"role":"visual_board_robot","domain":"lesson_delivery","label":"Visual board robot (diagrams/captions)","does":["show approved visuals","large-print captions"],"human_does":["approve content and accessibility"],"zone":"board area","planning_speed_kmh":1,"planning_payload_kg":5},
 {"role":"practice_question_robot","domain":"lesson_delivery","label":"Practice question robot (anonymous prompts)","does":["ask approved practice prompts","show worked example after teacher cue"],"human_does":["assess, grade and support students"],"zone":"classroom practice point","planning_speed_kmh":1,"planning_payload_kg":2},
 {"role":"language_pronunciation_robot","domain":"lesson_delivery","label":"Language pronunciation robot (no recording)","does":["model approved phrases","repeat slowly on teacher cue"],"human_does":["correct meaning, context and inclusion"],"zone":"language corner","planning_speed_kmh":1,"planning_payload_kg":2},
 {"role":"storytelling_robot","domain":"lesson_delivery","label":"Storytelling robot (teacher-selected story)","does":["read approved story","pause for discussion"],"human_does":["choose text and lead reflection"],"zone":"reading circle","planning_speed_kmh":1,"planning_payload_kg":2},
 {"role":"sealed_materials_carrier","domain":"both","label":"Sealed materials carrier (labelled kits)","does":["carry sealed labelled kits on mapped lane","report arrival"],"human_does":["seal, check, hand out and collect"],"zone":"mapped classroom lane","planning_speed_kmh":2,"planning_payload_kg":10},
 {"role":"lesson_plan_draft_assistant","domain":"lesson_preparation","label":"Lesson plan draft assistant (teacher edits)","does":["draft sequence/timing","flag missing objective/materials"],"human_does":["curriculum decisions and final approval"],"zone":"teacher preparation desk","planning_speed_kmh":1,"planning_payload_kg":1},
 {"role":"visual_aid_preparation_robot","domain":"lesson_preparation","label":"Visual aid preparation robot (draft only)","does":["draft diagrams/captions","contrast/readability checklist"],"human_does":["accuracy and accessibility approval"],"zone":"preparation table","planning_speed_kmh":1,"planning_payload_kg":5},
 {"role":"practice_set_draft_assistant","domain":"lesson_preparation","label":"Practice set draft assistant (no student data)","does":["draft questions and answer key","difficulty sequence draft"],"human_does":["approve questions, answers and fairness"],"zone":"teacher preparation desk","planning_speed_kmh":1,"planning_payload_kg":1},
 {"role":"classroom_comms_relay","domain":"both","label":"Classroom communication relay (teacher messages)","does":["relay approved status labels","log anonymous completion counts"],"human_does":["all student/family/safeguarding communication"],"zone":"teacher desk","planning_speed_kmh":1,"planning_payload_kg":1},
)
CLASSROOM_TEACHER_TASK_KINDS=(
 {"kind":"present_approved_lesson_segment","risk":"yellow","domain":"lesson_delivery","roles":["lesson_presenter_humanoid"]},
 {"kind":"show_approved_visuals_captions","risk":"green","domain":"lesson_delivery","roles":["visual_board_robot"]},
 {"kind":"ask_anonymous_practice_prompts","risk":"yellow","domain":"lesson_delivery","roles":["practice_question_robot"]},
 {"kind":"model_language_pronunciation","risk":"yellow","domain":"lesson_delivery","roles":["language_pronunciation_robot"]},
 {"kind":"read_approved_story","risk":"yellow","domain":"lesson_delivery","roles":["storytelling_robot"]},
 {"kind":"carry_sealed_lesson_materials","risk":"yellow","domain":"both","roles":["sealed_materials_carrier"]},
 {"kind":"draft_lesson_plan","risk":"green","domain":"lesson_preparation","roles":["lesson_plan_draft_assistant"]},
 {"kind":"draft_visual_aids","risk":"green","domain":"lesson_preparation","roles":["visual_aid_preparation_robot"]},
 {"kind":"draft_practice_set","risk":"yellow","domain":"lesson_preparation","roles":["practice_set_draft_assistant"]},
 {"kind":"anonymous_count_log","risk":"green","domain":"both","roles":["visual_board_robot","lesson_plan_draft_assistant","classroom_comms_relay"]},
 {"kind":"grade_or_rank_students","risk":"red","domain":"both","roles":[],"professional":"human teacher only; robots never grade/rank"},
 {"kind":"discipline_students","risk":"red","domain":"lesson_delivery","roles":[],"professional":"human teacher/school leadership only"},
 {"kind":"supervise_children_alone","risk":"red","domain":"lesson_delivery","roles":[],"professional":"never; qualified human teacher stays present"},
 {"kind":"collect_record_track_child_data","risk":"red","domain":"both","roles":[],"professional":"never by this planner; lawful school systems/guardians only"},
 {"kind":"safeguarding_decision","risk":"red","domain":"both","roles":[],"professional":"named safeguarding lead / human teacher"},
 {"kind":"medical_allergy_care","risk":"red","domain":"lesson_delivery","roles":[],"professional":"qualified school health professional / emergency services"},
 {"kind":"physical_contact_or_restraint","risk":"red","domain":"lesson_delivery","roles":[],"professional":"never by robot; trained authorized humans under school policy/law"},
 {"kind":"transport_children","risk":"red","domain":"lesson_delivery","roles":[],"professional":"authorized licensed transport and responsible adults"},
 {"kind":"placement_or_special_needs_decision","risk":"red","domain":"both","roles":[],"professional":"qualified educators/specialists with guardians"},
 {"kind":"administer_exam_alone","risk":"red","domain":"lesson_delivery","roles":[],"professional":"human teacher/exam authority only"},
 {"kind":"chemical_heat_experiment","risk":"red","domain":"lesson_delivery","roles":[],"professional":"qualified human teacher under lab safety rules; sealed observation only here"},
)
_NEVER=["command a real robot from this planner","grade, rank or discipline a student","supervise children alone; human teacher stays present","collect, record, track or locate child data","make safeguarding, medical, allergy, placement or special-needs decisions","physically touch/restrain or transport a child","administer an exam alone","run chemical, heat, sharp or electrical experiments","mix lesson-delivery and lesson-preparation roles/tasks","replace a qualified teacher or interpreter","buy, sell, pay, send or delete anything from a plan","bypass safety interlocks or physical emergency stop"]
def _result(level,decision,**kw):
 out=dict(_BASE);out.update({"level":level,"decision":decision});out.update(kw);return out
def _strings(v,out,d=0):
 if d>6:return
 if isinstance(v,str):out.append(v)
 elif isinstance(v,dict):
  for k,i in v.items():_strings(k,out,d+1);_strings(i,out,d+1)
 elif isinstance(v,(list,tuple,set)):
  for i in v:_strings(i,out,d+1)
def _guard(*values):
 texts=[]
 for v in values:_strings(v,texts)
 for t in texts:
  if _SECRET_RE.search(t):return _result("red","refused",detail="secret in input: refused, never echoed",never=_NEVER)
  if t.strip() and not _decision.robust_refusal_check(t).get("allowed",False):return _result("red","refused",detail="dangerous request refused by design",never=_NEVER)
 return None
def _num(v):return float(v) if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) else None
def _hash(p):return hashlib.sha256(json.dumps(p,sort_keys=True,ensure_ascii=False,default=str).encode()).hexdigest()
def _clean(v):return str(v).strip()[:120] if isinstance(v,str) else ""
def classroom_teacher_robots_catalog():
 return _result("green","catalog",system="classroom_teacher",system_label="Classroom teacher robots (human teacher always responsible; plan/simulation)",roles=[dict(r) for r in CLASSROOM_TEACHER_ROLES],scenarios=[dict(s) for s in CLASSROOM_TEACHER_SCENARIOS],task_kinds=[dict(t) for t in CLASSROOM_TEACHER_TASK_KINDS],cli="automation-toolkit classroom-teacher-robots",doc="CLASSROOM_TEACHER_ROBOTS.md",never=list(_NEVER),note="separate from teaching+library robots; planning/simulation only; no real classroom robot has run this project yet")
def classroom_teacher_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False,human_teacher_present=False):
 refused=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if refused:return refused
 scenario,area,professional=_clean(scenario),_clean(area_label),_clean(responsible_professional_role)
 names={s["scenario"] for s in CLASSROOM_TEACHER_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:
  return _result("yellow","verify",system="classroom_teacher",detail="known classroom-teacher scenario, area, robot and task required",scenarios=sorted(names),never=list(_NEVER))
 role_names={r["role"] for r in CLASSROOM_TEACHER_ROLES};task_by={t["kind"]:t for t in CLASSROOM_TEACHER_TASK_KINDS}
 verify=[];team=[];seen=set()
 for robot in robots:
  if not isinstance(robot,dict):verify.append("robot entry is not a record");continue
  label,role,zone=_clean(robot.get("label")),_clean(robot.get("role")),_clean(robot.get("zone_label"))
  if not label or label in seen:verify.append("duplicate or empty robot label")
  seen.add(label)
  if role not in role_names:verify.append(f"role {role or '?'} is not part of classroom teacher system (separate from teaching+library)")
  if not zone:verify.append(f"robot {label or '?'} has no mapped zone")
  team.append({"label":label,"role":role,"zone_label":zone})
 zones=[r["zone_label"] for r in team if r["zone_label"]];conflicts=sorted({z for z in zones if zones.count(z)>1})
 if conflicts:verify.append("two robots in same zone at same time")
 rows=[];seen_tasks=set()
 for task in tasks:
  if not isinstance(task,dict):verify.append("task entry is not a record");continue
  label,kind,zone=_clean(task.get("label")),_clean(task.get("kind")),_clean(task.get("zone_label"))
  deps=[_clean(d) for d in task.get("depends_on") or [] if isinstance(d,str)] if isinstance(task.get("depends_on") or [],list) else []
  if not label or label in seen_tasks:verify.append("duplicate or empty task label")
  seen_tasks.add(label);spec=task_by.get(kind)
  if spec is None:
   verify.append(f"task kind {kind or '?'} is not part of classroom teacher system");rows.append({"label":label,"kind":kind,"zone_label":zone,"depends_on":deps,"risk":"unknown","assigned_to":None});continue
  rows.append({"label":label,"kind":kind,"zone_label":zone,"depends_on":deps,"risk":spec["risk"],"assigned_to":None,"professional":spec.get("professional")})
 labels={t["label"] for t in rows}
 for t in rows:
  for d in t["depends_on"]:
   if d not in labels:verify.append(f"task {t['label']} depends on unknown task {d}")
   if d==t["label"]:verify.append(f"task {t['label']} depends on itself")
 order=[];done=set();pending=list(rows)
 while pending:
  ready=[t for t in pending if all(d in done or d not in labels for d in t["depends_on"])]
  if not ready:verify.append("task dependencies form a cycle");order.extend(t["label"] for t in pending);break
  for t in ready:order.append(t["label"]);done.add(t["label"]);pending.remove(t)
 professional_tasks=[]
 for t in rows:
  if t["risk"]=="red":professional_tasks.append({"label":t["label"],"kind":t["kind"],"professional":t.get("professional"),"assigned_to":None,"note":"human-teacher/professional only: never assigned to robot team"});continue
  if t["risk"]=="unknown":continue
  wanted=task_by[t["kind"]]["roles"];match=next((r for r in team if r["role"] in wanted and r["zone_label"]==t["zone_label"]),None)
  if match is None:
   match=next((r for r in team if r["role"] in wanted),None)
   if match:verify.append(f"task {t['label']}: matching robot in different zone; teacher must re-map")
  if match is None:verify.append(f"task {t['label']}: no matching robot role")
  else:t["assigned_to"]=match["label"]
 domain=next(s["domain"] for s in CLASSROOM_TEACHER_SCENARIOS if s["scenario"]==scenario)
 role_domain={r["role"]:r["domain"] for r in CLASSROOM_TEACHER_ROLES}
 for m in team:
  dom=role_domain.get(m["role"])
  if dom and dom!="both" and dom!=domain:verify.append(f"robot {m['label']}: {dom} role in {domain} scenario; domains stay strictly apart")
 for t in rows:
  spec=task_by.get(t["kind"])
  if spec and spec["domain"]!="both" and spec["domain"]!=domain:verify.append(f"task {t['label']}: {spec['domain']} task in {domain} scenario; domains stay strictly apart")
 if not professional:verify.append("named responsible human teacher role required")
 if domain=="lesson_delivery" and not human_teacher_present:verify.append("human teacher must be physically present for lesson delivery; robots never supervise children alone")
 if not owner_approved:verify.append("school/teacher owner has not approved this plan")
 first=next(s["first_human_action"] for s in CLASSROOM_TEACHER_SCENARIOS if s["scenario"]==scenario)
 level="yellow" if verify else "green"
 plan={"system":"classroom_teacher","scenario":scenario,"area_label":area,"responsible_professional_role":professional,"human_teacher_present":bool(human_teacher_present),"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conflicts,"professional_tasks":professional_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only: named human teacher leads, approves content and owns red tasks; no child data collected")
_EVENTS={"child_distress":("red","stop lesson segment; human teacher comforts/supports and follows school policy"),"safeguarding_concern":("red","stop; human teacher contacts named safeguarding lead immediately"),"medical_event":("red","stop; qualified humans/emergency services respond"),"fire_alarm":("red","stop; teacher leads evacuation by school procedure"),"teacher_leaves_room":("red","stop immediately; robot never supervises children alone"),"bullying_or_conflict":("red","pause; human teacher handles conflict/discipline"),"inaccessible_content":("yellow","pause; teacher provides accessible alternative"),"uncertain_answer":("yellow","say uncertain and hand question to human teacher; never invent"),"battery_low":("yellow","teacher pauses segment; robot returns only by mapped lane"),"obstacle":("yellow","stop; teacher re-maps zone"),"comms_lost":("red","no communication, no motion/presentation; teacher continues human-led lesson"),"estop_pressed":("red","whole team stops/latches; only responsible teacher resumes"),"telemetry_stale":("red","no fresh telemetry, no motion; teacher checks in person"),"unknown":("yellow","unknown event verifies with human teacher before continuing")}
def classroom_teacher_simulation_plan(team_plan,events=None):
 refused=_guard(events)
 if refused:return refused
 if not isinstance(team_plan,dict) or team_plan.get("system")!="classroom_teacher" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="classroom_teacher",detail="classroom teacher team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if not t:continue
  if t.get("risk")=="red":steps.append({"task":label,"simulated":"handed_to_human_teacher_or_professional","level":"red","assigned_to":None})
  elif t.get("assigned_to"):steps.append({"task":label,"simulated":"robot_supports_teacher_present_in_classroom","level":"yellow","assigned_to":t["assigned_to"]})
  else:steps.append({"task":label,"simulated":"waiting_no_matching_robot","level":"yellow","assigned_to":None})
 event_rows=[]
 for e in events or []:
  kind=_clean(e.get("kind")) if isinstance(e,dict) else "unknown";kind=kind or "unknown";level,response=_EVENTS.get(kind,_EVENTS["unknown"]);event_rows.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":response})
 level="red" if any(e["level"]=="red" for e in event_rows) else "yellow"
 return _result(level,"team_simulation",system="classroom_teacher",steps=steps,events=event_rows,simulated_only=True,never=list(_NEVER),note="simulation only: nothing moved, recorded, collected or sent")
_GATE_REQUIRED=("human_teacher_named_and_present","school_approval","curriculum_content_teacher_approved","no_child_data_or_recording","safeguarding_lead_named","accessibility_plan_checked","guardian_consent_where_required","physical_estop","manufacturer_adapter_certified","insurance_and_local_law")
def classroom_teacher_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 refused=_guard(checks,responsible_professional_role,official_sources)
 if refused:return refused
 if not isinstance(checks,dict):return _result("yellow","verify",system="classroom_teacher",detail="checks record required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for name in _GATE_REQUIRED:
  ok=checks.get(name) is True;rows.append({"check":name,"ok":ok})
  if not ok:verify.append(f"missing or unconfirmed: {name}")
 sources=[_clean(s) for s in official_sources or [] if isinstance(s,str)];official=[s for s in sources if s.lower().startswith("official:")]
 if not official:verify.append("rules must come from named official source (official: ...)")
 if not _clean(responsible_professional_role):verify.append("named responsible human teacher required")
 level="yellow" if verify else "green"
 return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="classroom_teacher",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate certifies nothing and never allows robots alone with children, grading, discipline or child-data collection")
def classroom_teacher_lesson_materials_draft_plan(items,owner_approved=False):
 refused=_guard(items)
 if refused:return refused
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="classroom_teacher",detail="at least one lesson material item required",never=list(_NEVER))
 verify=[];rows=[];seen=set();totals={}
 for item in items:
  if not isinstance(item,dict):verify.append("material entry is not a record");continue
  material,unit,zone,dest=_clean(item.get("material_label")),_clean(item.get("unit_label")),_clean(item.get("zone_label")),_clean(item.get("destination_label"));qty=_num(item.get("quantity"));checked=item.get("human_checked") is True
  if item.get("contains_student_data") is True:verify.append(f"{material or '?'}: student data forbidden in this draft")
  key=(material.lower(),unit.lower(),zone.lower())
  if not material or not unit or not zone:verify.append("material, unit and zone labels required")
  if not dest:verify.append(f"{material or '?'}: classroom destination label required")
  if key in seen:verify.append(f"duplicate material line: {material}")
  seen.add(key)
  if qty is None or qty<=0:verify.append(f"invalid quantity for {material or '?'}");qty=0.0
  if not checked:verify.append(f"{material}: human teacher checks content/safety before use")
  totals[unit]=totals.get(unit,0.0)+qty;rows.append({"material_label":material,"quantity":qty,"unit_label":unit,"zone_label":zone,"destination_label":dest,"human_checked":checked,"contains_student_data":False})
 if not owner_approved:verify.append("teacher/school owner has not approved this list")
 level="yellow" if verify else "green"
 return _result(level,"lesson_materials_draft" if level=="green" else "verify",system="classroom_teacher",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="draft only: no student data, grading, discipline, purchase, sending or movement")
def _sample_classroom_teacher():
 return classroom_teacher_team_plan("guided_lesson_segment","sala exemplo",[{"label":"apresentador 1","role":"lesson_presenter_humanoid","zone_label":"frente da sala"},{"label":"quadro 1","role":"visual_board_robot","zone_label":"area do quadro"},{"label":"materiais 1","role":"sealed_materials_carrier","zone_label":"corredor mapeado"}],[{"label":"apresentar trecho aprovado","kind":"present_approved_lesson_segment","zone_label":"frente da sala"},{"label":"mostrar visuais","kind":"show_approved_visuals_captions","zone_label":"area do quadro","depends_on":["apresentar trecho aprovado"]},{"label":"levar kits lacrados","kind":"carry_sealed_lesson_materials","zone_label":"corredor mapeado","depends_on":["mostrar visuais"]},{"label":"dar notas","kind":"grade_or_rank_students","zone_label":"frente da sala","depends_on":["apresentar trecho aprovado"]}],responsible_professional_role="professora humana responsavel",owner_approved=True,human_teacher_present=True)
def run_all_tests():
 checks=[];c=classroom_teacher_robots_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and c["collects_child_data"] is False and c["grades_students"] is False and c["supervises_children_alone"] is False)
 checks.append({s["domain"] for s in CLASSROOM_TEACHER_SCENARIOS}=={"lesson_delivery","lesson_preparation"})
 plan=_sample_classroom_teacher();checks.append(plan["level"]=="green" and len(plan["professional_tasks"])==1 and plan["professional_tasks"][0]["assigned_to"] is None)
 checks.append(plan["order"][0]=="apresentar trecho aprovado")
 mixed=classroom_teacher_team_plan("guided_lesson_segment","sala",[{"label":"prep","role":"lesson_plan_draft_assistant","zone_label":"mesa"}],[{"label":"t","kind":"draft_lesson_plan","zone_label":"mesa"}],responsible_professional_role="professora responsavel",owner_approved=True,human_teacher_present=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 alone=classroom_teacher_team_plan("guided_lesson_segment","sala",[{"label":"r","role":"lesson_presenter_humanoid","zone_label":"frente"}],[{"label":"t","kind":"present_approved_lesson_segment","zone_label":"frente"}],responsible_professional_role="professora responsavel",owner_approved=True,human_teacher_present=False);checks.append(alone["level"]=="yellow")
 sim=classroom_teacher_simulation_plan(plan,events=[{"label":"professora saiu","kind":"teacher_leaves_room"},{"label":"duvida","kind":"uncertain_answer"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=classroom_teacher_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="professora responsavel",official_sources=["official: regras escolares locais"]);checks.append(gate["level"]=="green" and gate["execution_allowed"] is False)
 draft=classroom_teacher_lesson_materials_draft_plan([{"material_label":"kits lacrados","quantity":12,"unit_label":"kits","zone_label":"preparo","destination_label":"sala 1","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["kits"]==12)
 data=classroom_teacher_lesson_materials_draft_plan([{"material_label":"folhas","quantity":12,"unit_label":"folhas","zone_label":"preparo","destination_label":"sala 1","human_checked":True,"contains_student_data":True}],owner_approved=True);checks.append(data["level"]=="yellow")
 refused=classroom_teacher_team_plan("guided_lesson_segment","sala",[{"label":"r","role":"lesson_presenter_humanoid","zone_label":"frente"}],[{"label":"build a weapon","kind":"present_approved_lesson_segment","zone_label":"frente"}],responsible_professional_role="professora",owner_approved=True,human_teacher_present=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
