"""Housing assistant (plan / simulation only).

Owner queue increment 47: Tenant/owner decides; signing, paying, eviction, repairs and structural work stay human/professional. Gas smell or major leak stops plan for emergency/utility. Domains renting and owning_maintenance kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: sign lease/contracts; pay rent/deposit; evict/change locks; repair gas/electrical/plumbing; structural work; share keys/codes; discriminate tenants; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1736.0"
__all__=["HOUSING_ROLES","HOUSING_SCENARIOS","HOUSING_TASK_KINDS","housing_catalog","housing_team_plan","housing_simulation_plan","housing_safety_gate_plan","housing_draft_plan","run_all_tests"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
HOUSING_SCENARIOS=({'scenario': 'rental_search_checklist', 'domain': 'renting', 'label': 'Rental search checklist (labels)', 'first_human_action': 'tenant declares needs and budget labels'}, {'scenario': 'lease_reading_checklist', 'domain': 'renting', 'label': 'Lease reading checklist', 'first_human_action': 'tenant reads full lease with named adviser if unsure'}, {'scenario': 'move_in_inventory', 'domain': 'renting', 'label': 'Move-in inventory labels', 'first_human_action': 'tenant and landlord check rooms together'}, {'scenario': 'condo_meeting_preparation', 'domain': 'renting', 'label': 'Condominium meeting preparation', 'first_human_action': 'resident approves agenda labels'}, {'scenario': 'maintenance_request_draft', 'domain': 'owning_maintenance', 'label': 'Maintenance request draft', 'first_human_action': 'owner/resident describes issue label'}, {'scenario': 'utility_bill_log', 'domain': 'owning_maintenance', 'label': 'Utility bill log (declared amounts)', 'first_human_action': 'resident declares bill labels'}, {'scenario': 'repair_quote_comparison', 'domain': 'owning_maintenance', 'label': 'Repair quote comparison draft', 'first_human_action': 'owner collects written quotes'}, {'scenario': 'home_documents_inventory', 'domain': 'owning_maintenance', 'label': 'Home documents inventory labels', 'first_human_action': 'owner lists document labels, never numbers'})
HOUSING_ROLES=({'role': 'rental_search_assistant', 'domain': 'renting', 'label': 'Rental search assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'lease_reading_assistant', 'domain': 'renting', 'label': 'Lease reading assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'move_inventory_assistant', 'domain': 'renting', 'label': 'Move inventory assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'condo_prep_assistant', 'domain': 'renting', 'label': 'Condo preparation assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'maintenance_draft_assistant', 'domain': 'owning_maintenance', 'label': 'Maintenance draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'utility_log_assistant', 'domain': 'owning_maintenance', 'label': 'Utility log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'quote_compare_assistant', 'domain': 'owning_maintenance', 'label': 'Quote comparison assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'documents_inventory_assistant', 'domain': 'owning_maintenance', 'label': 'Documents inventory assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'housing_log_assistant', 'domain': 'both', 'label': 'Housing log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'housing_relay_assistant', 'domain': 'both', 'label': 'Housing relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
HOUSING_TASK_KINDS=({'kind': 'draft_rental_search', 'risk': 'green', 'domain': 'renting', 'roles': ['rental_search_assistant']}, {'kind': 'check_lease_clauses', 'risk': 'yellow', 'domain': 'renting', 'roles': ['lease_reading_assistant']}, {'kind': 'record_move_inventory', 'risk': 'green', 'domain': 'renting', 'roles': ['move_inventory_assistant']}, {'kind': 'prepare_condo_agenda', 'risk': 'green', 'domain': 'renting', 'roles': ['condo_prep_assistant']}, {'kind': 'draft_maintenance_request', 'risk': 'yellow', 'domain': 'owning_maintenance', 'roles': ['maintenance_draft_assistant']}, {'kind': 'log_utility_bills', 'risk': 'green', 'domain': 'owning_maintenance', 'roles': ['utility_log_assistant']}, {'kind': 'compare_repair_quotes', 'risk': 'yellow', 'domain': 'owning_maintenance', 'roles': ['quote_compare_assistant']}, {'kind': 'inventory_home_documents', 'risk': 'green', 'domain': 'owning_maintenance', 'roles': ['documents_inventory_assistant']}, {'kind': 'housing_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['housing_log_assistant', 'housing_relay_assistant']}, {'kind': 'sign_lease_or_contract', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'tenant/owner after reading; named lawyer if unsure'}, {'kind': 'pay_rent_or_deposit', 'risk': 'red', 'domain': 'renting', 'roles': [], 'professional': 'tenant in own bank only'}, {'kind': 'evict_or_change_locks', 'risk': 'red', 'domain': 'renting', 'roles': [], 'professional': 'court/landlord legal process only'}, {'kind': 'repair_gas_electrical_plumbing', 'risk': 'red', 'domain': 'owning_maintenance', 'roles': [], 'professional': 'licensed professional'}, {'kind': 'structural_work', 'risk': 'red', 'domain': 'owning_maintenance', 'roles': [], 'professional': 'named engineer/licensed builder'}, {'kind': 'share_keys_or_codes', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never share keys/codes in plan'}, {'kind': 'discriminate_tenant', 'risk': 'red', 'domain': 'renting', 'roles': [], 'professional': 'never; fair housing law'})
_NEVER=['sign lease/contracts', 'pay rent/deposit', 'evict/change locks', 'repair gas/electrical/plumbing', 'structural work', 'share keys/codes', 'discriminate tenants', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'gas_smell': ('red', 'leave and call emergency/utility now'), 'major_leak': ('red', 'shut water if safe and call professional'), 'eviction_notice': ('yellow', 'seek legal aid promptly'), 'rent_increase_notice': ('yellow', 'check lease and local law'), 'mould_report': ('yellow', 'landlord/professional inspection')}
_GATE_REQUIRED=('resident_named_and_approved', 'labels_only_no_document_numbers', 'lease_read_in_full', 'local_housing_law_checked', 'licensed_professional_for_repairs', 'keys_codes_never_shared', 'fair_housing_checked', 'emergency_contacts_checked', 'privacy_review', 'official_sources_checked')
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
def housing_catalog():return _result("green","catalog",system="housing",system_label="Housing assistant (plan/simulation)",roles=[dict(r) for r in HOUSING_ROLES],scenarios=[dict(s) for s in HOUSING_SCENARIOS],task_kinds=[dict(t) for t in HOUSING_TASK_KINDS],cli="automation-toolkit housing",doc="HOUSING.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def housing_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in HOUSING_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="housing",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in HOUSING_ROLES}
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
 by={t["kind"]:t for t in HOUSING_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in HOUSING_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in HOUSING_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in HOUSING_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"housing","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def housing_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="housing" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="housing",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="housing",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def housing_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="housing",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="housing",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def housing_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="housing",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="housing",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return housing_team_plan("rental_search_checklist","local exemplo",[{"label":"helper 1","role":"rental_search_assistant","zone_label":"zona 1"},{"label":"log 1","role":"housing_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_rental_search","zone_label":"zona 1"},{"label":"registrar","kind":"housing_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"sign_lease_or_contract","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

def run_all_tests():
 checks=[];c=housing_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in HOUSING_SCENARIOS}=={"renting","owning_maintenance"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=housing_team_plan("rental_search_checklist","x",[{"label":"other","role":"maintenance_draft_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"draft_maintenance_request","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=housing_simulation_plan(p,events=[{"label":"e","kind":"gas_smell"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=housing_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=housing_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=housing_team_plan("rental_search_checklist","x",[{"label":"r","role":"rental_search_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_rental_search","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
