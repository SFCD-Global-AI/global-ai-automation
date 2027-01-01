"""Preventive health testable categories (plan / simulation only).

Refinement queue increment 64: Testable preventive-health categories first: vaccination/screening reminders, activity/sleep routines, appointment prep and label read-back; prevention and follow-up strictly apart, never diagnosis/prescription/dose/triage. Domains prevention and follow_up kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: diagnose; prescribe or change dose; interpret medical test results; decide emergency triage; collect health records; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1753.0"
__all__=["PREVENTIVE_HEALTH_ROLES","PREVENTIVE_HEALTH_SCENARIOS","PREVENTIVE_HEALTH_TASK_KINDS","preventive_health_catalog","preventive_health_team_plan","preventive_health_simulation_plan","preventive_health_safety_gate_plan","preventive_health_draft_plan","run_all_tests","build_preventive_health","validate_feedback_submission",'build_preventive_health_plan','red_flag_escalation_plan']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
PREVENTIVE_HEALTH_SCENARIOS=({'scenario': 'vaccination_reminder', 'domain': 'prevention', 'label': 'Vaccination reminder labels', 'first_human_action': 'person confirms official record'}, {'scenario': 'screening_reminder', 'domain': 'prevention', 'label': 'Screening reminder labels', 'first_human_action': 'person confirms eligibility with clinician'}, {'scenario': 'activity_routine', 'domain': 'prevention', 'label': 'Activity routine draft', 'first_human_action': 'person chooses gentle activity'}, {'scenario': 'sleep_routine', 'domain': 'prevention', 'label': 'Sleep routine draft', 'first_human_action': 'person chooses bedtime routine'}, {'scenario': 'appointment_prep', 'domain': 'follow_up', 'label': 'Appointment preparation checklist', 'first_human_action': 'person confirms appointment'}, {'scenario': 'medication_label_check', 'domain': 'follow_up', 'label': 'Medication label read-back', 'first_human_action': 'pharmacist/clinician confirms label'}, {'scenario': 'symptom_diary_labels', 'domain': 'follow_up', 'label': 'Symptom diary labels for clinician', 'first_human_action': 'person declares labels only'}, {'scenario': 'follow_up_reminder', 'domain': 'follow_up', 'label': 'Follow-up reminder draft', 'first_human_action': 'clinician sets follow-up'})
PREVENTIVE_HEALTH_ROLES=({'role': 'vaccination_reminder_assistant', 'domain': 'prevention', 'label': 'Vaccination reminder labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'screening_reminder_assistant', 'domain': 'prevention', 'label': 'Screening reminder labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'activity_routine_assistant', 'domain': 'prevention', 'label': 'Activity routine draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'sleep_routine_assistant', 'domain': 'prevention', 'label': 'Sleep routine draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'appointment_prep_assistant', 'domain': 'follow_up', 'label': 'Appointment preparation checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'medication_label_check_assistant', 'domain': 'follow_up', 'label': 'Medication label read-back assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'symptom_diary_labels_assistant', 'domain': 'follow_up', 'label': 'Symptom diary labels for clinician assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'follow_up_reminder_assistant', 'domain': 'follow_up', 'label': 'Follow-up reminder draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'preventive_log_assistant', 'domain': 'both', 'label': 'Preventive log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'preventive_relay_assistant', 'domain': 'both', 'label': 'Preventive relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
PREVENTIVE_HEALTH_TASK_KINDS=({'kind': 'plan_vaccination_reminder', 'risk': 'green', 'domain': 'prevention', 'roles': ['vaccination_reminder_assistant']}, {'kind': 'plan_screening_reminder', 'risk': 'yellow', 'domain': 'prevention', 'roles': ['screening_reminder_assistant']}, {'kind': 'draft_activity_routine', 'risk': 'green', 'domain': 'prevention', 'roles': ['activity_routine_assistant']}, {'kind': 'draft_sleep_routine', 'risk': 'green', 'domain': 'prevention', 'roles': ['sleep_routine_assistant']}, {'kind': 'prepare_appointment_checklist', 'risk': 'green', 'domain': 'follow_up', 'roles': ['appointment_prep_assistant']}, {'kind': 'read_back_medication_label', 'risk': 'yellow', 'domain': 'follow_up', 'roles': ['medication_label_check_assistant']}, {'kind': 'label_symptom_diary', 'risk': 'yellow', 'domain': 'follow_up', 'roles': ['symptom_diary_labels_assistant']}, {'kind': 'draft_follow_up_reminder', 'risk': 'green', 'domain': 'follow_up', 'roles': ['follow_up_reminder_assistant']}, {'kind': 'preventive_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['preventive_log_assistant', 'preventive_relay_assistant']}, {'kind': 'diagnose_condition', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed clinician only'}, {'kind': 'prescribe_or_change_dose', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed clinician only'}, {'kind': 'interpret_test_result', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed clinician only'}, {'kind': 'emergency_triage_decision', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'emergency services/clinician only'})
_NEVER=['diagnose', 'prescribe or change dose', 'interpret medical test results', 'decide emergency triage', 'collect health records', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'chest_pain_or_breathing_difficulty': ('red', 'stop plan; call emergency services now'), 'fever_or_worsening_symptom': ('yellow', 'contact clinician promptly'), 'missed_dose_declared': ('yellow', 'ask pharmacist/clinician; never double dose on plan advice')}
_GATE_REQUIRED=('consent_given', 'official_guidance_checked', 'clinician_named', 'emergency_route_known', 'no_health_record_stored', 'labels_only', 'accessibility_checked', 'local_law_checked', 'privacy_review', 'owner_approved')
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
def preventive_health_catalog():return _result("green","catalog",system="preventive_health",system_label="Preventive health testable categories (plan/simulation)",roles=[dict(r) for r in PREVENTIVE_HEALTH_ROLES],scenarios=[dict(s) for s in PREVENTIVE_HEALTH_SCENARIOS],task_kinds=[dict(t) for t in PREVENTIVE_HEALTH_TASK_KINDS],cli="automation-toolkit preventive-health",doc="PREVENTIVE_HEALTH.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def preventive_health_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in PREVENTIVE_HEALTH_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="preventive_health",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in PREVENTIVE_HEALTH_ROLES}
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
 by={t["kind"]:t for t in PREVENTIVE_HEALTH_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in PREVENTIVE_HEALTH_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in PREVENTIVE_HEALTH_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in PREVENTIVE_HEALTH_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"preventive_health","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def preventive_health_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="preventive_health" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="preventive_health",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="preventive_health",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def preventive_health_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="preventive_health",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="preventive_health",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def preventive_health_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="preventive_health",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="preventive_health",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return preventive_health_team_plan("vaccination_reminder","local exemplo",[{"label":"helper 1","role":"vaccination_reminder_assistant","zone_label":"zona 1"},{"label":"log 1","role":"preventive_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"plan_vaccination_reminder","zone_label":"zona 1"},{"label":"registrar","kind":"preventive_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"diagnose_condition","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


def build_preventive_health_plan(age_band='adult',declared_due_labels=None,consent=False):
 """Reminder/checklist draft from declared labels only; no diagnosis."""
 r=_guard(age_band,declared_due_labels)
 if r:return r
 if age_band not in ('child','adult','older_adult'):return _result('yellow','verify',system='preventive_health',detail='known age band required',never=list(_NEVER))
 if consent is not True:return _result('yellow','verify',system='preventive_health',detail='explicit consent required',never=list(_NEVER))
 labels=[_clean(x) for x in declared_due_labels or [] if isinstance(x,str) and _clean(x)][:20]
 steps=[{'label':x,'action':'confirm with official record/clinician before acting','zone':'yellow'} for x in labels] or [{'label':'no due labels declared','action':'ask clinician what is due','zone':'yellow'}]
 return _result('green','preventive_health_draft',system='preventive_health',age_band=age_band,steps=steps,diagnoses=False,prescribes=False,note='reminders only; clinician decides eligibility, diagnosis and dose')
def red_flag_escalation_plan(declared_labels=None):
 labels=' '.join(_clean(x).lower() for x in declared_labels or [] if isinstance(x,str))
 urgent=any(k in labels for k in ('chest pain','breathing','unconscious','severe bleeding','stroke'))
 return _result('red' if urgent else 'yellow','escalate_now' if urgent else 'contact_clinician',system='preventive_health',action='call emergency services now' if urgent else 'contact a clinician promptly',diagnoses=False,note='escalation guidance only, never triage decision')

def run_all_tests():
 checks=[];c=preventive_health_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in PREVENTIVE_HEALTH_SCENARIOS}=={'prevention','follow_up'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=preventive_health_team_plan("vaccination_reminder","x",[{"label":"other","role":"appointment_prep_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"prepare_appointment_checklist","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=preventive_health_simulation_plan(p,events=[{"label":"e","kind":"chest_pain_or_breathing_difficulty"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=preventive_health_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=preventive_health_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=preventive_health_team_plan("vaccination_reminder","x",[{"label":"r","role":"vaccination_reminder_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"plan_vaccination_reminder","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
