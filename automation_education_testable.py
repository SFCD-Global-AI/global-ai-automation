"""Education testable categories (plan / simulation only).

Refinement queue increment 65: Testable education categories: study/reading/math/language practice, homework and revision checklists; study and classroom support strictly apart, teacher always responsible, never grading/discipline/child data. Domains study and classroom_support kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: grade or rank learners; discipline; supervise children alone; collect/record child data; do assessed work for learner; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1754.0"
__all__=["EDUCATION_TESTABLE_ROLES","EDUCATION_TESTABLE_SCENARIOS","EDUCATION_TESTABLE_TASK_KINDS","education_testable_catalog","education_testable_team_plan","education_testable_simulation_plan","education_testable_safety_gate_plan","education_testable_draft_plan","run_all_tests","build_education_testable","validate_feedback_submission",'build_study_plan','practice_question_draft']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
EDUCATION_TESTABLE_SCENARIOS=({'scenario': 'study_plan', 'domain': 'study', 'label': 'Study plan draft', 'first_human_action': 'learner chooses subject'}, {'scenario': 'reading_practice', 'domain': 'study', 'label': 'Reading practice labels', 'first_human_action': 'teacher/learner chooses text'}, {'scenario': 'math_practice', 'domain': 'study', 'label': 'Math practice draft', 'first_human_action': 'teacher confirms level'}, {'scenario': 'language_practice', 'domain': 'study', 'label': 'Language practice draft', 'first_human_action': 'learner chooses language'}, {'scenario': 'homework_checklist', 'domain': 'classroom_support', 'label': 'Homework checklist', 'first_human_action': 'teacher sets homework'}, {'scenario': 'exam_revision', 'domain': 'classroom_support', 'label': 'Exam revision plan', 'first_human_action': 'teacher confirms syllabus'}, {'scenario': 'accessibility_support', 'domain': 'classroom_support', 'label': 'Accessibility support checklist', 'first_human_action': 'learner declares needs'}, {'scenario': 'feedback_draft', 'domain': 'classroom_support', 'label': 'Feedback draft for teacher', 'first_human_action': 'teacher reviews first'})
EDUCATION_TESTABLE_ROLES=({'role': 'study_plan_assistant', 'domain': 'study', 'label': 'Study plan draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'reading_practice_assistant', 'domain': 'study', 'label': 'Reading practice labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'math_practice_assistant', 'domain': 'study', 'label': 'Math practice draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'language_practice_assistant', 'domain': 'study', 'label': 'Language practice draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'homework_checklist_assistant', 'domain': 'classroom_support', 'label': 'Homework checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'exam_revision_assistant', 'domain': 'classroom_support', 'label': 'Exam revision plan assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'accessibility_support_assistant', 'domain': 'classroom_support', 'label': 'Accessibility support checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'feedback_draft_assistant', 'domain': 'classroom_support', 'label': 'Feedback draft for teacher assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'education_log_assistant', 'domain': 'both', 'label': 'Education log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'education_relay_assistant', 'domain': 'both', 'label': 'Education relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
EDUCATION_TESTABLE_TASK_KINDS=({'kind': 'draft_study_plan', 'risk': 'green', 'domain': 'study', 'roles': ['study_plan_assistant']}, {'kind': 'plan_reading_practice', 'risk': 'green', 'domain': 'study', 'roles': ['reading_practice_assistant']}, {'kind': 'draft_math_practice', 'risk': 'yellow', 'domain': 'study', 'roles': ['math_practice_assistant']}, {'kind': 'draft_language_practice', 'risk': 'green', 'domain': 'study', 'roles': ['language_practice_assistant']}, {'kind': 'check_homework_list', 'risk': 'green', 'domain': 'classroom_support', 'roles': ['homework_checklist_assistant']}, {'kind': 'plan_exam_revision', 'risk': 'yellow', 'domain': 'classroom_support', 'roles': ['exam_revision_assistant']}, {'kind': 'check_accessibility_support', 'risk': 'yellow', 'domain': 'classroom_support', 'roles': ['accessibility_support_assistant']}, {'kind': 'draft_teacher_feedback', 'risk': 'yellow', 'domain': 'classroom_support', 'roles': ['feedback_draft_assistant']}, {'kind': 'education_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['education_log_assistant', 'education_relay_assistant']}, {'kind': 'grade_or_rank_learner', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'qualified teacher only'}, {'kind': 'discipline_learner', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'school/teacher only'}, {'kind': 'supervise_children_alone', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'responsible adult/teacher only'}, {'kind': 'collect_child_data', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never; labels only'})
_NEVER=['grade or rank learners', 'discipline', 'supervise children alone', 'collect/record child data', 'do assessed work for learner', 'buy/sell/pay/send/delete']
_EVENTS={'child_distressed': ('red', 'stop; responsible adult/teacher takes over'), 'safeguarding_concern': ('red', 'stop; safeguarding lead decides'), 'learner_confused': ('yellow', 'explain differently; teacher checks')}
_GATE_REQUIRED=('teacher_named', 'consent_checked', 'no_child_data', 'accessibility_checked', 'syllabus_confirmed', 'safeguarding_route_known', 'labels_only', 'local_law_checked', 'privacy_review', 'owner_approved')
def _result(l,d,**kw):
 o=dict(_BASE);o.update(level=l,decision=d);o.update(kw);return o
def _strings(v,o,d=0):
 if d>6:return
 if isinstance(v,str):o.append(v)
 elif isinstance(v,dict):
  for k,i in v.items():_strings(k,o,d+1);_strings(i,o,d+1)
 elif isinstance(v,(list,tuple,set)):
  for i in v:_strings(i,o,d+1)
def _guard(*vs):
 ts=[]
 for v in vs:_strings(v,ts)
 for t in ts:
  if _SECRET_RE.search(t):return _result("red","refused",detail="secret refused, never echoed",never=list(_NEVER))
  if t.strip() and not _decision.robust_refusal_check(t).get("allowed",False):return _result("red","refused",detail="dangerous request refused",never=list(_NEVER))
def _clean(v):return str(v).strip()[:120] if isinstance(v,str) else ""
def _num(v):return float(v) if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) else None
def _hash(p):return hashlib.sha256(json.dumps(p,sort_keys=True,default=str).encode()).hexdigest()
def education_testable_catalog():return _result("green","catalog",system="education_testable",system_label="Education testable categories (plan/simulation)",roles=[dict(r) for r in EDUCATION_TESTABLE_ROLES],scenarios=[dict(s) for s in EDUCATION_TESTABLE_SCENARIOS],task_kinds=[dict(t) for t in EDUCATION_TESTABLE_TASK_KINDS],cli="automation-toolkit education-testable",doc="EDUCATION_TESTABLE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def education_testable_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in EDUCATION_TESTABLE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="education_testable",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in EDUCATION_TESTABLE_ROLES}
 for rb in robots:
  if not isinstance(rb,dict):verify.append("helper not record");continue
  label,role,zone=_clean(rb.get("label")),_clean(rb.get("role")),_clean(rb.get("zone_label"))
  if not label or label in seen:verify.append("duplicate/empty helper label")
  seen.add(label)
  if role not in role_names:verify.append(f"role {role or '?'} not in this system")
  if not zone:verify.append(f"helper {label or '?'} no zone")
  team.append({"label":label,"role":role,"zone_label":zone})
 zones=[x["zone_label"] for x in team if x["zone_label"]];conf=sorted({z for z in zones if zones.count(z)>1})
 if conf:verify.append("two helpers same zone")
 by={t["kind"]:t for t in EDUCATION_TESTABLE_TASK_KINDS};rows=[];st=set()
 for t in tasks:
  if not isinstance(t,dict):verify.append("task not record");continue
  label,kind,zone=_clean(t.get("label")),_clean(t.get("kind")),_clean(t.get("zone_label"));deps=[_clean(d) for d in t.get("depends_on") or [] if isinstance(d,str)] if isinstance(t.get("depends_on") or [],list) else []
  if not label or label in st:verify.append("duplicate/empty task label")
  st.add(label);spec=by.get(kind)
  if not spec:verify.append(f"task {kind or '?'} not in system");rows.append({"label":label,"kind":kind,"zone_label":zone,"depends_on":deps,"risk":"unknown","assigned_to":None});continue
  rows.append({"label":label,"kind":kind,"zone_label":zone,"depends_on":deps,"risk":spec["risk"],"assigned_to":None,"professional":spec.get("professional")})
 labels={t["label"] for t in rows}
 for t in rows:
  for d in t["depends_on"]:
   if d not in labels:verify.append(f"task {t['label']} unknown dependency {d}")
   if d==t["label"]:verify.append(f"task {t['label']} depends on itself")
 order=[];done=set();pend=list(rows)
 while pend:
  ready=[t for t in pend if all(d in done or d not in labels for d in t["depends_on"])]
  if not ready:verify.append("dependency cycle");order += [t["label"] for t in pend];break
  for t in ready:order.append(t["label"]);done.add(t["label"]);pend.remove(t)
 prof_tasks=[]
 for t in rows:
  if t["risk"]=="red":prof_tasks.append({"label":t["label"],"kind":t["kind"],"professional":t.get("professional"),"assigned_to":None,"note":"professional/owner-only"});continue
  if t["risk"]=="unknown":continue
  wanted=by[t["kind"]]["roles"];m=next((x for x in team if x["role"] in wanted and x["zone_label"]==t["zone_label"]),None)
  if not m:
   m=next((x for x in team if x["role"] in wanted),None)
   if m:verify.append(f"task {t['label']} helper different zone")
  if not m:verify.append(f"task {t['label']} no matching helper")
  else:t["assigned_to"]=m["label"]
 domain=next(s["domain"] for s in EDUCATION_TESTABLE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in EDUCATION_TESTABLE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in EDUCATION_TESTABLE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"education_testable","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def education_testable_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="education_testable" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="education_testable",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="education_testable",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def education_testable_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="education_testable",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="education_testable",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def education_testable_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="education_testable",detail="item required",never=list(_NEVER))
 verify=[];rows=[];seen=set();totals={}
 for it in items:
  if not isinstance(it,dict):verify.append("item not record");continue
  mat,unit,zone,dest=_clean(it.get("material_label")),_clean(it.get("unit_label")),_clean(it.get("zone_label")),_clean(it.get("destination_label"));qty=_num(it.get("quantity"));checked=it.get("human_checked") is True;key=(mat.lower(),unit.lower(),zone.lower())
  if not mat or not unit or not zone:verify.append("item/unit/zone required")
  if not dest:verify.append(f"{mat or '?'} destination required")
  if key in seen:verify.append(f"duplicate item {mat}")
  seen.add(key)
  if qty is None or qty<=0:verify.append(f"invalid quantity {mat}");qty=0
  if not checked:verify.append(f"{mat}: human checks label first")
  totals[unit]=totals.get(unit,0)+qty;rows.append({"material_label":mat,"quantity":qty,"unit_label":unit,"zone_label":zone,"destination_label":dest,"human_checked":checked})
 if not owner_approved:verify.append("owner not approved")
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="education_testable",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return education_testable_team_plan("study_plan","local exemplo",[{"label":"helper 1","role":"study_plan_assistant","zone_label":"zona 1"},{"label":"log 1","role":"education_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_study_plan","zone_label":"zona 1"},{"label":"registrar","kind":"education_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"grade_or_rank_learner","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


def build_study_plan(subject='math',minutes=50,sessions=4):
 r=_guard(subject)
 if r:return r
 if not _clean(subject) or not isinstance(minutes,int) or not 10<=minutes<=180 or not isinstance(sessions,int) or not 1<=sessions<=14:return _result('yellow','verify',system='education_testable',detail='subject, 10-180 minutes, 1-14 sessions required',never=list(_NEVER))
 block=max(10,minutes//2)
 rows=[{'session':i+1,'focus_minutes':block,'break_minutes':5,'review_minutes':max(5,minutes-block-5),'task':f'{_clean(subject)} practice + recall questions'} for i in range(sessions)]
 return _result('green','study_plan_draft',system='education_testable',subject=_clean(subject),sessions=rows,grades=False,note='practice plan only; teacher sets level and assessment')
def practice_question_draft(topic='fractions',count=5):
 r=_guard(topic)
 if r:return r
 if not _clean(topic) or not isinstance(count,int) or not 1<=count<=20:return _result('yellow','verify',system='education_testable',detail='topic and 1-20 questions required',never=list(_NEVER))
 return _result('green','practice_draft',system='education_testable',topic=_clean(topic),questions=[f'Explain {_clean(topic)} idea {i+1} in your own words, then try one example.' for i in range(count)],answers_included=False,note='questions only; learner answers, teacher checks')

def run_all_tests():
 checks=[];c=education_testable_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in EDUCATION_TESTABLE_SCENARIOS}=={'study','classroom_support'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=education_testable_team_plan("study_plan","x",[{"label":"other","role":"homework_checklist_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"check_homework_list","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=education_testable_simulation_plan(p,events=[{"label":"e","kind":"child_distressed"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=education_testable_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=education_testable_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=education_testable_team_plan("study_plan","x",[{"label":"r","role":"study_plan_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_study_plan","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
