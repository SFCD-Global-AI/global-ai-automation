"""Gyms assistant (plan / simulation only).

Owner queue increment 51: Qualified instructor/manager decides training and safety; medical advice, child supervision, equipment repair, charges, tracking and damaged equipment stay human/professional. Chest pain/collapse stops plan for emergency services. Domains member_support and facility kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: prescribe training/medical advice; supervise children alone; repair equipment; charge member cards; record/track members; use damaged equipment; open member lockers; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1740.0"
__all__=["GYMS_ROLES","GYMS_SCENARIOS","GYMS_TASK_KINDS","gyms_catalog","gyms_team_plan","gyms_simulation_plan","gyms_safety_gate_plan","gyms_draft_plan","run_all_tests"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
GYMS_SCENARIOS=({'scenario': 'class_schedule_draft', 'domain': 'member_support', 'label': 'Class schedule draft', 'first_human_action': 'manager/instructor approves schedule'}, {'scenario': 'equipment_orientation_labels', 'domain': 'member_support', 'label': 'Equipment orientation labels', 'first_human_action': 'qualified instructor confirms labels'}, {'scenario': 'attendance_labels_consent', 'domain': 'member_support', 'label': 'Attendance labels with consent', 'first_human_action': 'member consents to label'}, {'scenario': 'accessibility_support_labels', 'domain': 'member_support', 'label': 'Accessibility support labels', 'first_human_action': 'member consents to labels shared'}, {'scenario': 'equipment_visual_inspection', 'domain': 'facility', 'label': 'Equipment visual inspection log', 'first_human_action': 'trained staff inspects in person'}, {'scenario': 'cleaning_schedule', 'domain': 'facility', 'label': 'Cleaning schedule checklist', 'first_human_action': 'manager approves schedule'}, {'scenario': 'locker_area_checklist', 'domain': 'facility', 'label': 'Locker area checklist', 'first_human_action': 'staff checks area without opening lockers'}, {'scenario': 'maintenance_report_draft', 'domain': 'facility', 'label': 'Maintenance report draft', 'first_human_action': 'manager reviews report'})
GYMS_ROLES=({'role': 'class_schedule_assistant', 'domain': 'member_support', 'label': 'Class schedule assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'orientation_label_assistant', 'domain': 'member_support', 'label': 'Orientation label assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'attendance_label_assistant', 'domain': 'member_support', 'label': 'Attendance label assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'accessibility_support_assistant', 'domain': 'member_support', 'label': 'Accessibility support assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'equipment_inspection_assistant', 'domain': 'facility', 'label': 'Equipment inspection assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'gym_cleaning_assistant', 'domain': 'facility', 'label': 'Gym cleaning assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'locker_checklist_assistant', 'domain': 'facility', 'label': 'Locker checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'gym_maintenance_assistant', 'domain': 'facility', 'label': 'Gym maintenance assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'gym_log_assistant', 'domain': 'both', 'label': 'Gym log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'gym_relay_assistant', 'domain': 'both', 'label': 'Gym relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
GYMS_TASK_KINDS=({'kind': 'draft_class_schedule', 'risk': 'green', 'domain': 'member_support', 'roles': ['class_schedule_assistant']}, {'kind': 'review_orientation_labels', 'risk': 'yellow', 'domain': 'member_support', 'roles': ['orientation_label_assistant']}, {'kind': 'log_attendance_labels', 'risk': 'yellow', 'domain': 'member_support', 'roles': ['attendance_label_assistant']}, {'kind': 'record_accessibility_labels', 'risk': 'yellow', 'domain': 'member_support', 'roles': ['accessibility_support_assistant']}, {'kind': 'log_visual_inspection', 'risk': 'yellow', 'domain': 'facility', 'roles': ['equipment_inspection_assistant']}, {'kind': 'plan_gym_cleaning', 'risk': 'green', 'domain': 'facility', 'roles': ['gym_cleaning_assistant']}, {'kind': 'check_locker_area', 'risk': 'green', 'domain': 'facility', 'roles': ['locker_checklist_assistant']}, {'kind': 'draft_gym_maintenance_report', 'risk': 'yellow', 'domain': 'facility', 'roles': ['gym_maintenance_assistant']}, {'kind': 'gym_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['gym_log_assistant', 'gym_relay_assistant']}, {'kind': 'prescribe_training_or_medical', 'risk': 'red', 'domain': 'member_support', 'roles': [], 'professional': 'qualified instructor/health professional'}, {'kind': 'supervise_children_alone', 'risk': 'red', 'domain': 'member_support', 'roles': [], 'professional': 'qualified responsible adult present'}, {'kind': 'repair_equipment', 'risk': 'red', 'domain': 'facility', 'roles': [], 'professional': 'qualified technician/manufacturer'}, {'kind': 'charge_member_card', 'risk': 'red', 'domain': 'member_support', 'roles': [], 'professional': 'authorized staff in payment system only'}, {'kind': 'record_track_members', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never record/track members here'}, {'kind': 'use_damaged_equipment', 'risk': 'red', 'domain': 'facility', 'roles': [], 'professional': 'never; take out of service per manager'}, {'kind': 'open_member_locker', 'risk': 'red', 'domain': 'facility', 'roles': [], 'professional': 'manager/policy/law only'})
_NEVER=['prescribe training/medical advice', 'supervise children alone', 'repair equipment', 'charge member cards', 'record/track members', 'use damaged equipment', 'open member lockers', 'buy/sell/pay/send/delete']
_EVENTS={'chest_pain_or_collapse': ('red', 'call emergency services and trained first aider now'), 'damaged_cable_or_machine': ('yellow', 'take out of service and manager/technician decides'), 'child_unattended': ('yellow', 'responsible adult/manager now'), 'wet_floor': ('yellow', 'mark area and clean per procedure'), 'aggressive_behaviour': ('yellow', 'manager/security decides; do not confront')}
_GATE_REQUIRED=('manager_named_and_approved', 'instructor_qualified_named', 'consent_for_member_labels', 'privacy_checked', 'equipment_inspection_by_trained_staff', 'damaged_equipment_out_of_service', 'first_aid_plan_checked', 'child_supervision_policy_checked', 'official_sources_checked', 'local_law_checked')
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
def gyms_catalog():return _result("green","catalog",system="gyms",system_label="Gyms assistant (plan/simulation)",roles=[dict(r) for r in GYMS_ROLES],scenarios=[dict(s) for s in GYMS_SCENARIOS],task_kinds=[dict(t) for t in GYMS_TASK_KINDS],cli="automation-toolkit gyms",doc="GYMS.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def gyms_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in GYMS_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="gyms",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in GYMS_ROLES}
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
 by={t["kind"]:t for t in GYMS_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in GYMS_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in GYMS_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in GYMS_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"gyms","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def gyms_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="gyms" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="gyms",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="gyms",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def gyms_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="gyms",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="gyms",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def gyms_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="gyms",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="gyms",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return gyms_team_plan("class_schedule_draft","local exemplo",[{"label":"helper 1","role":"class_schedule_assistant","zone_label":"zona 1"},{"label":"log 1","role":"gym_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_class_schedule","zone_label":"zona 1"},{"label":"registrar","kind":"gym_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"prescribe_training_or_medical","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

def run_all_tests():
 checks=[];c=gyms_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in GYMS_SCENARIOS}=={"member_support","facility"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=gyms_team_plan("class_schedule_draft","x",[{"label":"other","role":"equipment_inspection_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"log_visual_inspection","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=gyms_simulation_plan(p,events=[{"label":"e","kind":"chest_pain_or_collapse"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=gyms_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=gyms_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=gyms_team_plan("class_schedule_draft","x",[{"label":"r","role":"class_schedule_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_class_schedule","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
