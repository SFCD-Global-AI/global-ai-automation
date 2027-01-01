"""Workshops / repair shops assistant (plan / simulation only).

Owner queue increment 52: Qualified technician/manager decides repair safety; brakes/steering/airbags, high voltage, test drives, chemical disposal, charges and unsafe release stay human/professional. Leak, injury or fire risk stops plan for emergency/manager. Domains customer_jobs and workshop_floor kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: repair brakes/steering/airbags; high-voltage work; test-drive vehicles; dispose chemicals; charge customer cards; release unsafe vehicles; share customer personal data; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1741.0"
__all__=["WORKSHOPS_ROLES","WORKSHOPS_SCENARIOS","WORKSHOPS_TASK_KINDS","workshops_catalog","workshops_team_plan","workshops_simulation_plan","workshops_safety_gate_plan","workshops_draft_plan","run_all_tests"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
WORKSHOPS_SCENARIOS=({'scenario': 'job_intake_labels', 'domain': 'customer_jobs', 'label': 'Job intake labels checklist', 'first_human_action': 'manager confirms job label'}, {'scenario': 'quote_draft', 'domain': 'customer_jobs', 'label': 'Quote draft labels', 'first_human_action': 'owner/manager approves quote'}, {'scenario': 'parts_labels_log', 'domain': 'customer_jobs', 'label': 'Parts labels log', 'first_human_action': 'technician checks part labels'}, {'scenario': 'pickup_checklist', 'domain': 'customer_jobs', 'label': 'Pickup checklist labels', 'first_human_action': 'manager confirms pickup label'}, {'scenario': 'bench_schedule_draft', 'domain': 'workshop_floor', 'label': 'Bench schedule draft', 'first_human_action': 'workshop lead approves schedule'}, {'scenario': 'tool_inventory_log', 'domain': 'workshop_floor', 'label': 'Tool inventory log', 'first_human_action': 'staff counts tools in person'}, {'scenario': 'safety_checklist', 'domain': 'workshop_floor', 'label': 'Workshop safety checklist', 'first_human_action': 'safety lead approves checklist'}, {'scenario': 'waste_labels_log', 'domain': 'workshop_floor', 'label': 'Waste labels log', 'first_human_action': 'manager confirms waste stream labels'})
WORKSHOPS_ROLES=({'role': 'job_intake_assistant', 'domain': 'customer_jobs', 'label': 'Job intake assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'quote_draft_assistant', 'domain': 'customer_jobs', 'label': 'Quote draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'parts_label_assistant', 'domain': 'customer_jobs', 'label': 'Parts label assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'pickup_checklist_assistant', 'domain': 'customer_jobs', 'label': 'Pickup checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'bench_schedule_assistant', 'domain': 'workshop_floor', 'label': 'Bench schedule assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'tool_inventory_assistant', 'domain': 'workshop_floor', 'label': 'Tool inventory assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'safety_checklist_assistant', 'domain': 'workshop_floor', 'label': 'Safety checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'waste_label_assistant', 'domain': 'workshop_floor', 'label': 'Waste label assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'workshop_log_assistant', 'domain': 'both', 'label': 'Workshop log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'workshop_relay_assistant', 'domain': 'both', 'label': 'Workshop relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
WORKSHOPS_TASK_KINDS=({'kind': 'draft_job_intake', 'risk': 'green', 'domain': 'customer_jobs', 'roles': ['job_intake_assistant']}, {'kind': 'draft_quote_labels', 'risk': 'yellow', 'domain': 'customer_jobs', 'roles': ['quote_draft_assistant']}, {'kind': 'log_parts_labels', 'risk': 'yellow', 'domain': 'customer_jobs', 'roles': ['parts_label_assistant']}, {'kind': 'plan_pickup_checklist', 'risk': 'green', 'domain': 'customer_jobs', 'roles': ['pickup_checklist_assistant']}, {'kind': 'draft_bench_schedule', 'risk': 'green', 'domain': 'workshop_floor', 'roles': ['bench_schedule_assistant']}, {'kind': 'log_tool_inventory', 'risk': 'green', 'domain': 'workshop_floor', 'roles': ['tool_inventory_assistant']}, {'kind': 'review_safety_checklist', 'risk': 'yellow', 'domain': 'workshop_floor', 'roles': ['safety_checklist_assistant']}, {'kind': 'log_waste_labels', 'risk': 'yellow', 'domain': 'workshop_floor', 'roles': ['waste_label_assistant']}, {'kind': 'workshop_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['workshop_log_assistant', 'workshop_relay_assistant']}, {'kind': 'repair_brakes_steering_airbag', 'risk': 'red', 'domain': 'workshop_floor', 'roles': [], 'professional': 'qualified technician with manufacturer procedure'}, {'kind': 'high_voltage_work', 'risk': 'red', 'domain': 'workshop_floor', 'roles': [], 'professional': 'qualified high-voltage technician'}, {'kind': 'test_drive_vehicle', 'risk': 'red', 'domain': 'customer_jobs', 'roles': [], 'professional': 'licensed authorized driver'}, {'kind': 'dispose_chemicals', 'risk': 'red', 'domain': 'workshop_floor', 'roles': [], 'professional': 'licensed waste stream'}, {'kind': 'charge_customer_card', 'risk': 'red', 'domain': 'customer_jobs', 'roles': [], 'professional': 'authorized staff in payment system only'}, {'kind': 'release_unsafe_vehicle', 'risk': 'red', 'domain': 'customer_jobs', 'roles': [], 'professional': 'never; manager/technician decides safety'}, {'kind': 'share_customer_data', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'consent and privacy law; labels only here'})
_NEVER=['repair brakes/steering/airbags', 'high-voltage work', 'test-drive vehicles', 'dispose chemicals', 'charge customer cards', 'release unsafe vehicles', 'share customer personal data', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'fuel_or_chemical_leak': ('red', 'evacuate ignition sources and call emergency/manager'), 'worker_injury': ('red', 'first aid and emergency services if needed'), 'vehicle_fire_risk': ('red', 'evacuate and call emergency services'), 'unsafe_vehicle_found': ('yellow', 'manager/technician decides; do not release'), 'tool_missing': ('yellow', 'lead checks before job continues')}
_GATE_REQUIRED=('manager_named_and_approved', 'qualified_technician_named', 'manufacturer_procedures_checked', 'customer_privacy_checked', 'parts_labels_checked_in_person', 'waste_streams_licensed', 'safety_equipment_checked', 'payment_authorized_staff_only', 'official_sources_checked', 'local_law_checked')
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
def workshops_catalog():return _result("green","catalog",system="workshops",system_label="Workshops / repair shops assistant (plan/simulation)",roles=[dict(r) for r in WORKSHOPS_ROLES],scenarios=[dict(s) for s in WORKSHOPS_SCENARIOS],task_kinds=[dict(t) for t in WORKSHOPS_TASK_KINDS],cli="automation-toolkit workshops",doc="WORKSHOPS.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def workshops_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in WORKSHOPS_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="workshops",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in WORKSHOPS_ROLES}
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
 by={t["kind"]:t for t in WORKSHOPS_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in WORKSHOPS_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in WORKSHOPS_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in WORKSHOPS_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"workshops","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def workshops_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="workshops" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="workshops",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="workshops",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def workshops_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="workshops",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="workshops",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def workshops_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="workshops",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="workshops",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return workshops_team_plan("job_intake_labels","local exemplo",[{"label":"helper 1","role":"job_intake_assistant","zone_label":"zona 1"},{"label":"log 1","role":"workshop_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_job_intake","zone_label":"zona 1"},{"label":"registrar","kind":"workshop_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"test_drive_vehicle","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

def run_all_tests():
 checks=[];c=workshops_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in WORKSHOPS_SCENARIOS}=={"customer_jobs","workshop_floor"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=workshops_team_plan("job_intake_labels","x",[{"label":"other","role":"bench_schedule_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"draft_bench_schedule","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=workshops_simulation_plan(p,events=[{"label":"e","kind":"fuel_or_chemical_leak"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=workshops_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=workshops_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=workshops_team_plan("job_intake_labels","x",[{"label":"r","role":"job_intake_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_job_intake","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
