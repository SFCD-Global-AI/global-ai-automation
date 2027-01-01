"""Local transport testable categories (plan / simulation only).

Refinement queue: Accessible trip/official timetable/fare/school-route planning and vehicle/bicycle/cargo/maintenance readiness; trip planning and vehicle readiness strictly apart, never driving/repairing/deciding safety. Domains trip_planning and vehicle_readiness kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: drive vehicles; repair brakes/steering/airbags; decide route safety; transport children alone; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1766.0"
__all__=['LOCAL_TRANSPORT_TESTABLE_ROLES', 'LOCAL_TRANSPORT_TESTABLE_SCENARIOS', 'LOCAL_TRANSPORT_TESTABLE_TASK_KINDS', 'local_transport_testable_catalog', 'local_transport_testable_team_plan', 'local_transport_testable_simulation_plan', 'local_transport_testable_safety_gate_plan', 'local_transport_testable_draft_plan', 'run_all_tests', 'build_local_transport_testable', 'validate_feedback_submission', 'accessible_trip_plan', 'vehicle_pre_trip_checklist']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
LOCAL_TRANSPORT_TESTABLE_SCENARIOS=({'scenario': 'accessible_trip', 'domain': 'trip_planning', 'label': 'Accessible trip plan draft', 'first_human_action': 'traveler declares access needs'}, {'scenario': 'official_timetable', 'domain': 'trip_planning', 'label': 'Official timetable read-back', 'first_human_action': 'official source named'}, {'scenario': 'fare_label_check', 'domain': 'trip_planning', 'label': 'Fare label checklist', 'first_human_action': 'official fare source named'}, {'scenario': 'school_route_labels', 'domain': 'trip_planning', 'label': 'School route label draft', 'first_human_action': 'responsible adult named'}, {'scenario': 'pre_trip_checklist', 'domain': 'vehicle_readiness', 'label': 'Vehicle pre-trip checklist', 'first_human_action': 'licensed driver named'}, {'scenario': 'bicycle_checklist', 'domain': 'vehicle_readiness', 'label': 'Bicycle readiness checklist', 'first_human_action': 'owner declares bicycle label'}, {'scenario': 'cargo_labels', 'domain': 'vehicle_readiness', 'label': 'Cargo label draft', 'first_human_action': 'driver declares load labels'}, {'scenario': 'maintenance_reminder', 'domain': 'vehicle_readiness', 'label': 'Maintenance reminder draft', 'first_human_action': 'owner declares service labels'})
LOCAL_TRANSPORT_TESTABLE_ROLES=({'role': 'accessible_trip_assistant', 'domain': 'trip_planning', 'label': 'Accessible trip plan draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'official_timetable_assistant', 'domain': 'trip_planning', 'label': 'Official timetable read-back assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'fare_label_check_assistant', 'domain': 'trip_planning', 'label': 'Fare label checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'school_route_labels_assistant', 'domain': 'trip_planning', 'label': 'School route label draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'pre_trip_checklist_assistant', 'domain': 'vehicle_readiness', 'label': 'Vehicle pre-trip checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'bicycle_checklist_assistant', 'domain': 'vehicle_readiness', 'label': 'Bicycle readiness checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'cargo_labels_assistant', 'domain': 'vehicle_readiness', 'label': 'Cargo label draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'maintenance_reminder_assistant', 'domain': 'vehicle_readiness', 'label': 'Maintenance reminder draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'transport_log_assistant', 'domain': 'both', 'label': 'Local transport testable categories log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'transport_relay_assistant', 'domain': 'both', 'label': 'Local transport testable categories relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
LOCAL_TRANSPORT_TESTABLE_TASK_KINDS=({'kind': 'plan_accessible_trip', 'risk': 'yellow', 'domain': 'trip_planning', 'roles': ['accessible_trip_assistant']}, {'kind': 'plan_official_timetable', 'risk': 'yellow', 'domain': 'trip_planning', 'roles': ['official_timetable_assistant']}, {'kind': 'plan_fare_label_check', 'risk': 'yellow', 'domain': 'trip_planning', 'roles': ['fare_label_check_assistant']}, {'kind': 'draft_school_route_labels', 'risk': 'yellow', 'domain': 'trip_planning', 'roles': ['school_route_labels_assistant']}, {'kind': 'plan_pre_trip_checklist', 'risk': 'yellow', 'domain': 'vehicle_readiness', 'roles': ['pre_trip_checklist_assistant']}, {'kind': 'plan_bicycle_checklist', 'risk': 'green', 'domain': 'vehicle_readiness', 'roles': ['bicycle_checklist_assistant']}, {'kind': 'draft_cargo_labels', 'risk': 'yellow', 'domain': 'vehicle_readiness', 'roles': ['cargo_labels_assistant']}, {'kind': 'draft_maintenance_reminder', 'risk': 'green', 'domain': 'vehicle_readiness', 'roles': ['maintenance_reminder_assistant']}, {'kind': 'transport_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['transport_log_assistant', 'transport_relay_assistant']}, {'kind': 'drive_vehicle', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed driver only'}, {'kind': 'repair_brakes_steering', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'qualified mechanic only'}, {'kind': 'decide_route_safety', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'driver/official authority only'}, {'kind': 'transport_children_alone', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'responsible adult/authorized service only'})
_NEVER=['drive vehicles', 'repair brakes/steering/airbags', 'decide route safety', 'transport children alone', 'buy/sell/pay/send/delete']
_EVENTS={'brake_or_steering_warning': ('red', 'do not drive; qualified mechanic inspects'), 'official_service_cancelled': ('yellow', 'follow official update; responsible person chooses alternative'), 'child_missing': ('red', 'call emergency services/responsible authority now')}
_GATE_REQUIRED=('official_source_checked', 'licensed_driver_named', 'consent_for_access_needs', 'labels_only', 'vehicle_human_checked', 'cargo_declared', 'emergency_contact_declared', 'owner_approved')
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
def local_transport_testable_catalog():return _result("green","catalog",system="local_transport_testable",system_label="Local transport testable categories (plan/simulation)",roles=[dict(r) for r in LOCAL_TRANSPORT_TESTABLE_ROLES],scenarios=[dict(s) for s in LOCAL_TRANSPORT_TESTABLE_SCENARIOS],task_kinds=[dict(t) for t in LOCAL_TRANSPORT_TESTABLE_TASK_KINDS],cli="automation-toolkit local-transport-testable",doc="LOCAL_TRANSPORT_TESTABLE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def local_transport_testable_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in LOCAL_TRANSPORT_TESTABLE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="local_transport_testable",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in LOCAL_TRANSPORT_TESTABLE_ROLES}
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
 by={t["kind"]:t for t in LOCAL_TRANSPORT_TESTABLE_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in LOCAL_TRANSPORT_TESTABLE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in LOCAL_TRANSPORT_TESTABLE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in LOCAL_TRANSPORT_TESTABLE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"local_transport_testable","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def local_transport_testable_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="local_transport_testable" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="local_transport_testable",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="local_transport_testable",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def local_transport_testable_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="local_transport_testable",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="local_transport_testable",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def local_transport_testable_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="local_transport_testable",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="local_transport_testable",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return local_transport_testable_team_plan("accessible_trip","local exemplo",[{"label":"helper 1","role":"accessible_trip_assistant","zone_label":"zona 1"},{"label":"log 1","role":"transport_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"plan_accessible_trip","zone_label":"zona 1"},{"label":"registrar","kind":"transport_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"drive_vehicle","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


def accessible_trip_plan(declared_needs=None,consent=False,official_source=''):
 r=_guard(declared_needs,official_source)
 if r:return r
 if consent is not True or not _clean(official_source).lower().startswith('official:'):return _result('yellow','verify',system='local_transport_testable',detail='consent and official: source required',never=list(_NEVER))
 needs=[_clean(x) for x in declared_needs or [] if isinstance(x,str) and _clean(x)][:20]
 return _result('green','accessible_trip_draft',system='local_transport_testable',needs=needs,official_source=_clean(official_source),steps=['confirm step-free boarding','confirm accessible stop/toilet labels','confirm service time with official source','traveler/responsible person decides'],books_or_pays=False,note='trip draft only; operator/traveler decides')
def vehicle_pre_trip_checklist(declared_labels=None):
 r=_guard(declared_labels)
 if r:return r
 have={_clean(x).lower() for x in declared_labels or [] if isinstance(x,str)}
 required=('lights','tires','mirrors','seatbelts','fuel_or_charge','documents','warning_triangle')
 rows=[{'item':x,'declared_checked':x in have} for x in required]
 return _result('green' if all(x['declared_checked'] for x in rows) else 'yellow','pre_trip_checklist',system='local_transport_testable',items=rows,missing=[x['item'] for x in rows if not x['declared_checked']],drives=False,repairs=False,note='licensed driver/mechanic decides roadworthiness; warning signs mean do not drive')

def run_all_tests():
 checks=[];c=local_transport_testable_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in LOCAL_TRANSPORT_TESTABLE_SCENARIOS}=={'vehicle_readiness', 'trip_planning'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=local_transport_testable_team_plan("accessible_trip","x",[{"label":"other","role":"pre_trip_checklist_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"plan_pre_trip_checklist","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=local_transport_testable_simulation_plan(p,events=[{"label":"e","kind":'brake_or_steering_warning'}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=local_transport_testable_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=local_transport_testable_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=local_transport_testable_team_plan("accessible_trip","x",[{"label":"r","role":"accessible_trip_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"plan_accessible_trip","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
