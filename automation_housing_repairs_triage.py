"""Housing repairs triage testable categories (plan / simulation only).

Grand queue increment 90: Repair intake, urgency labels, photo-label log and landlord message drafts apart from trades scheduling labels; never repairs gas/electrical/structural, enters homes or decides eviction. Domains repair_intake and trades_scheduling kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: repair gas/electrical/structural systems; enter a home alone; decide eviction or rent; share tenant personal data; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1779.0"
__all__=['HOUSING_REPAIRS_TRIAGE_ROLES','HOUSING_REPAIRS_TRIAGE_SCENARIOS','HOUSING_REPAIRS_TRIAGE_TASK_KINDS','housing_repairs_triage_catalog','housing_repairs_triage_team_plan','housing_repairs_triage_simulation_plan','housing_repairs_triage_safety_gate_plan','housing_repairs_triage_draft_plan','run_all_tests','build_housing_repairs_triage','validate_housing_repairs_triage']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
HOUSING_REPAIRS_TRIAGE_SCENARIOS=({'scenario': 'repair_intake', 'domain': 'repair_intake', 'label': 'Repair request intake labels', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'urgency_labels', 'domain': 'repair_intake', 'label': 'Urgency label draft', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'photo_labels', 'domain': 'repair_intake', 'label': 'Photo label log (no people)', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'landlord_draft', 'domain': 'repair_intake', 'label': 'Landlord message draft', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'visit_windows', 'domain': 'trades_scheduling', 'label': 'Visit window labels', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'parts_labels', 'domain': 'trades_scheduling', 'label': 'Parts label list', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'access_labels', 'domain': 'trades_scheduling', 'label': 'Access consent labels', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'completion_log', 'domain': 'trades_scheduling', 'label': 'Completion label log', 'first_human_action': 'responsible person declares labels'})
HOUSING_REPAIRS_TRIAGE_ROLES=({'role': 'repair_intake_assistant', 'domain': 'repair_intake', 'label': 'Repair request intake labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'urgency_labels_assistant', 'domain': 'repair_intake', 'label': 'Urgency label draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'photo_labels_assistant', 'domain': 'repair_intake', 'label': 'Photo label log (no people) assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'landlord_draft_assistant', 'domain': 'repair_intake', 'label': 'Landlord message draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'visit_windows_assistant', 'domain': 'trades_scheduling', 'label': 'Visit window labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'parts_labels_assistant', 'domain': 'trades_scheduling', 'label': 'Parts label list assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'access_labels_assistant', 'domain': 'trades_scheduling', 'label': 'Access consent labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'completion_log_assistant', 'domain': 'trades_scheduling', 'label': 'Completion label log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'housing_repairs_triage_log_assistant', 'domain': 'both', 'label': 'Housing repairs triage testable categories log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'housing_repairs_triage_relay_assistant', 'domain': 'both', 'label': 'Housing repairs triage testable categories relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
HOUSING_REPAIRS_TRIAGE_TASK_KINDS=({'kind': 'intake_repair_labels', 'risk': 'yellow', 'domain': 'repair_intake', 'roles': ['repair_intake_assistant']}, {'kind': 'draft_urgency_labels', 'risk': 'yellow', 'domain': 'repair_intake', 'roles': ['urgency_labels_assistant']}, {'kind': 'log_photo_labels', 'risk': 'yellow', 'domain': 'repair_intake', 'roles': ['photo_labels_assistant']}, {'kind': 'draft_landlord_message', 'risk': 'yellow', 'domain': 'repair_intake', 'roles': ['landlord_draft_assistant']}, {'kind': 'label_visit_windows', 'risk': 'yellow', 'domain': 'trades_scheduling', 'roles': ['visit_windows_assistant']}, {'kind': 'list_parts_labels', 'risk': 'yellow', 'domain': 'trades_scheduling', 'roles': ['parts_labels_assistant']}, {'kind': 'label_access_consent', 'risk': 'yellow', 'domain': 'trades_scheduling', 'roles': ['access_labels_assistant']}, {'kind': 'log_completion_labels', 'risk': 'yellow', 'domain': 'trades_scheduling', 'roles': ['completion_log_assistant']}, {'kind': 'housing_repairs_triage_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['housing_repairs_triage_log_assistant', 'housing_repairs_triage_relay_assistant']}, {'kind': 'repair_gas_electrical', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed tradesperson only'}, {'kind': 'structural_repair', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed engineer/builder only'}, {'kind': 'enter_home_alone', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never'}, {'kind': 'decide_eviction', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'court/landlord legal process only'})
_NEVER=['repair gas/electrical/structural systems', 'enter a home alone', 'decide eviction or rent', 'share tenant personal data', 'buy/sell/pay/send/delete']
_EVENTS={'gas_smell_reported': ('red', 'leave-and-call-emergency draft; utility/emergency services decide'), 'water_flooding': ('yellow', 'shutoff label draft; licensed plumber/utility'), 'no_heat_vulnerable': ('yellow', 'welfare check draft; responsible person decides')}
_GATE_REQUIRED=('responsible_named', 'consent_checked', 'urgency_labels_declared', 'official_guidance_checked', 'access_limits_shown', 'tenant_privacy_checked', 'trades_named', 'owner_approved')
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
def housing_repairs_triage_catalog():return _result("green","catalog",system="housing_repairs_triage",system_label="Housing repairs triage testable categories (plan/simulation)",roles=[dict(r) for r in HOUSING_REPAIRS_TRIAGE_ROLES],scenarios=[dict(s) for s in HOUSING_REPAIRS_TRIAGE_SCENARIOS],task_kinds=[dict(t) for t in HOUSING_REPAIRS_TRIAGE_TASK_KINDS],cli="automation-toolkit housing-repairs-triage",doc="HOUSING_REPAIRS_TRIAGE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def housing_repairs_triage_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in HOUSING_REPAIRS_TRIAGE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="housing_repairs_triage",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in HOUSING_REPAIRS_TRIAGE_ROLES}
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
 by={t["kind"]:t for t in HOUSING_REPAIRS_TRIAGE_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in HOUSING_REPAIRS_TRIAGE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in HOUSING_REPAIRS_TRIAGE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in HOUSING_REPAIRS_TRIAGE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"housing_repairs_triage","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def housing_repairs_triage_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="housing_repairs_triage" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="housing_repairs_triage",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="housing_repairs_triage",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def housing_repairs_triage_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="housing_repairs_triage",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="housing_repairs_triage",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def housing_repairs_triage_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="housing_repairs_triage",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="housing_repairs_triage",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return housing_repairs_triage_team_plan("repair_intake","local exemplo",[{"label":"helper 1","role":"repair_intake_assistant","zone_label":"zona 1"},{"label":"log 1","role":"housing_repairs_triage_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"intake_repair_labels","zone_label":"zona 1"},{"label":"registrar","kind":"housing_repairs_triage_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"repair_gas_electrical","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


_DEEP_FIELDS=('title','preconditions','steps','approval_stop','edge_cases','rollback','tests','accessibility_labels','language_labels','evidence_labels')
def build_housing_repairs_triage(recipes=None):
 r=_guard(recipes)
 if r:return r
 if not isinstance(recipes,list) or not recipes:return _result('yellow','verify',system='housing_repairs_triage',detail='recipe label records required',never=list(_NEVER))
 rows=[]
 for rec in recipes[:50]:
  if not isinstance(rec,dict):continue
  title=_clean(rec.get('title')) or 'untitled recipe'
  rows.append({'title':title,'preconditions':['named responsible person','consent where people are involved','official source where rules matter'],'steps':['read declared labels','draft plan/checklist','stop at approval point','human decides'],'approval_stop':'before spend/send/delete/move or red task','edge_cases':['missing/duplicate labels','person distressed','official guidance changed','dangerous request refused'],'rollback':['discard draft','restore previous labels','record what changed'],'tests':['catalog','domain separation','red task unassigned','secret/dangerous refusal','simulation event'],'accessibility_labels':['plain language','large-print draft','captions/audio-description labels'],'language_labels':['essential phrases only unless native-reviewed'],'evidence_labels':['experimental','no real-world proof claimed']})
 return _result('green','housing_repairs_triage_draft',system='housing_repairs_triage',recipes=rows,auto_publishes=False,executes=False,note='deep draft only; maintainer reviews, tests and decides publication')
def validate_housing_repairs_triage(pack=None):
 recipes=pack.get('recipes') if isinstance(pack,dict) else None
 r=_guard([x.get('title') for x in recipes if isinstance(x,dict)] if isinstance(recipes,list) else None)
 if r:return r
 if not isinstance(recipes,list) or not recipes:return _result('yellow','verify',system='housing_repairs_triage',detail='pack with recipes required',never=list(_NEVER))
 rows=[]
 for rec in recipes[:50]:
  if not isinstance(rec,dict):continue
  missing=[f for f in _DEEP_FIELDS if not rec.get(f)]
  rows.append({'title':_clean(rec.get('title')) or 'untitled','missing':missing,'complete':not missing})
 complete=all(x['complete'] for x in rows) and bool(rows)
 return _result('green' if complete else 'yellow','housing_repairs_triage_validation',system='housing_repairs_triage',recipes=rows,complete=complete,certifies=False,note='structure validation only; not safety certification or real-world proof')

def run_all_tests():
 checks=[];c=housing_repairs_triage_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in HOUSING_REPAIRS_TRIAGE_SCENARIOS}=={'repair_intake','trades_scheduling'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=housing_repairs_triage_team_plan("repair_intake","x",[{"label":"other","role":"visit_windows_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"label_visit_windows","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=housing_repairs_triage_simulation_plan(p,events=[{"label":"e","kind":'gas_smell_reported'}]);checks.append(sim["level"]=='red' and sim["simulated_only"])
 gate=housing_repairs_triage_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=housing_repairs_triage_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=housing_repairs_triage_team_plan("repair_intake","x",[{"label":"r","role":"repair_intake_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"intake_repair_labels","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
