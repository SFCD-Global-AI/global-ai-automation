"""Food security testable categories (plan / simulation only).

Grand queue increment 81: Pantry/community-fridge/meal/donation plans and stock/expiry/supplier/waste records; food access and food records strictly apart, never serve expired food or decide food safety. Domains food_access and food_records kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: serve expired food; decide food safety; sell donated food; handle hazardous waste; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1770.0"
__all__=['FOOD_SECURITY_TESTABLE_ROLES', 'FOOD_SECURITY_TESTABLE_SCENARIOS', 'FOOD_SECURITY_TESTABLE_TASK_KINDS', 'food_security_testable_catalog', 'food_security_testable_team_plan', 'food_security_testable_simulation_plan', 'food_security_testable_safety_gate_plan', 'food_security_testable_draft_plan', 'run_all_tests', 'build_food_security_testable', 'validate_feedback_submission', 'build_food_security_testable', 'validate_food_security_testable']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
FOOD_SECURITY_TESTABLE_SCENARIOS=({'scenario': 'pantry_rotation', 'domain': 'food_access', 'label': 'Pantry rotation by expiry labels', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'community_fridge', 'domain': 'food_access', 'label': 'Community fridge label checklist', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'meal_planning', 'domain': 'food_access', 'label': 'Meal planning from declared stock', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'donation_intake', 'domain': 'food_access', 'label': 'Food donation intake labels', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'stock_count', 'domain': 'food_records', 'label': 'Stock count by category', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'expiry_log', 'domain': 'food_records', 'label': 'Expiry label log', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'supplier_list', 'domain': 'food_records', 'label': 'Supplier list draft', 'first_human_action': 'responsible person declares labels'}, {'scenario': 'waste_log', 'domain': 'food_records', 'label': 'Food waste log', 'first_human_action': 'responsible person declares labels'})
FOOD_SECURITY_TESTABLE_ROLES=({'role': 'pantry_rotation_assistant', 'domain': 'food_access', 'label': 'Pantry rotation by expiry labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'community_fridge_assistant', 'domain': 'food_access', 'label': 'Community fridge label checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'meal_planning_assistant', 'domain': 'food_access', 'label': 'Meal planning from declared stock assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'donation_intake_assistant', 'domain': 'food_access', 'label': 'Food donation intake labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'stock_count_assistant', 'domain': 'food_records', 'label': 'Stock count by category assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'expiry_log_assistant', 'domain': 'food_records', 'label': 'Expiry label log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'supplier_list_assistant', 'domain': 'food_records', 'label': 'Supplier list draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'waste_log_assistant', 'domain': 'food_records', 'label': 'Food waste log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'food_log_assistant', 'domain': 'both', 'label': 'Food security testable categories log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'food_relay_assistant', 'domain': 'both', 'label': 'Food security testable categories relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
FOOD_SECURITY_TESTABLE_TASK_KINDS=({'kind': 'plan_pantry_rotation', 'risk': 'yellow', 'domain': 'food_access', 'roles': ['pantry_rotation_assistant']}, {'kind': 'plan_community_fridge', 'risk': 'yellow', 'domain': 'food_access', 'roles': ['community_fridge_assistant']}, {'kind': 'plan_meals', 'risk': 'yellow', 'domain': 'food_access', 'roles': ['meal_planning_assistant']}, {'kind': 'plan_donation_intake', 'risk': 'yellow', 'domain': 'food_access', 'roles': ['donation_intake_assistant']}, {'kind': 'count_stock', 'risk': 'yellow', 'domain': 'food_records', 'roles': ['stock_count_assistant']}, {'kind': 'log_expiry_labels', 'risk': 'yellow', 'domain': 'food_records', 'roles': ['expiry_log_assistant']}, {'kind': 'draft_supplier_list', 'risk': 'yellow', 'domain': 'food_records', 'roles': ['supplier_list_assistant']}, {'kind': 'log_food_waste', 'risk': 'yellow', 'domain': 'food_records', 'roles': ['waste_log_assistant']}, {'kind': 'food_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['food_log_assistant', 'food_relay_assistant']}, {'kind': 'serve_expired_food', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'food-safety responsible only'}, {'kind': 'decide_food_safety', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'qualified inspector only'}, {'kind': 'sell_donated_food', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never'}, {'kind': 'handle_hazardous_food_waste', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed handler only'})
_NEVER=['serve expired food', 'decide food safety', 'sell donated food', 'handle hazardous waste', 'buy/sell/pay/send/delete']
_EVENTS={'expired_food_found': ('red', 'stop; food-safety responsible decides disposal'), 'fridge_temperature_alarm': ('red', 'stop; responsible checks with thermometer'), 'donation_unlabeled': ('yellow', 'hold unlabeled donation for human check')}
_GATE_REQUIRED=('responsible_named', 'expiry_labels_checked', 'storage_rules_official', 'allergen_labels_present', 'donation_source_declared', 'temperature_log_declared', 'waste_route_official', 'owner_approved')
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
def food_security_testable_catalog():return _result("green","catalog",system="food_security_testable",system_label="Food security testable categories (plan/simulation)",roles=[dict(r) for r in FOOD_SECURITY_TESTABLE_ROLES],scenarios=[dict(s) for s in FOOD_SECURITY_TESTABLE_SCENARIOS],task_kinds=[dict(t) for t in FOOD_SECURITY_TESTABLE_TASK_KINDS],cli="automation-toolkit food-security-testable",doc="FOOD_SECURITY_TESTABLE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def food_security_testable_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in FOOD_SECURITY_TESTABLE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="food_security_testable",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in FOOD_SECURITY_TESTABLE_ROLES}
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
 by={t["kind"]:t for t in FOOD_SECURITY_TESTABLE_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in FOOD_SECURITY_TESTABLE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in FOOD_SECURITY_TESTABLE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in FOOD_SECURITY_TESTABLE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"food_security_testable","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def food_security_testable_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="food_security_testable" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="food_security_testable",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="food_security_testable",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def food_security_testable_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="food_security_testable",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="food_security_testable",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def food_security_testable_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="food_security_testable",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="food_security_testable",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return food_security_testable_team_plan("pantry_rotation","local exemplo",[{"label":"helper 1","role":"pantry_rotation_assistant","zone_label":"zona 1"},{"label":"log 1","role":"food_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"plan_pantry_rotation","zone_label":"zona 1"},{"label":"registrar","kind":"food_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"serve_expired_food","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


_DEEP_FIELDS=('title','preconditions','steps','approval_stop','edge_cases','rollback','tests','accessibility_labels','language_labels','evidence_labels')
def build_food_security_testable(recipes=None):
 r=_guard(recipes)
 if r:return r
 if not isinstance(recipes,list) or not recipes:return _result('yellow','verify',system='food_security_testable',detail='recipe label records required',never=list(_NEVER))
 rows=[]
 for rec in recipes[:50]:
  if not isinstance(rec,dict):continue
  title=_clean(rec.get('title')) or 'untitled recipe'
  rows.append({'title':title,'preconditions':['named responsible person','consent where people are involved','official source where rules matter'],'steps':['read declared labels','draft plan/checklist','stop at approval point','human decides'],'approval_stop':'before spend/send/delete/move or red task','edge_cases':['missing/duplicate labels','person distressed','official guidance changed','dangerous request refused'],'rollback':['discard draft','restore previous labels','record what changed'],'tests':['catalog','domain separation','red task unassigned','secret/dangerous refusal','simulation event'],'accessibility_labels':['plain language','large-print draft','captions/audio-description labels'],'language_labels':['essential phrases only unless native-reviewed'],'evidence_labels':['experimental','no real-world proof claimed']})
 return _result('green','food_security_testable_draft',system='food_security_testable',recipes=rows,auto_publishes=False,executes=False,note='deep draft only; maintainer reviews, tests and decides publication')
def validate_food_security_testable(pack=None):
 recipes=pack.get('recipes') if isinstance(pack,dict) else None
 r=_guard([x.get('title') for x in recipes if isinstance(x,dict)] if isinstance(recipes,list) else None)
 if r:return r
 if not isinstance(recipes,list) or not recipes:return _result('yellow','verify',system='food_security_testable',detail='pack with recipes required',never=list(_NEVER))
 rows=[]
 for rec in recipes[:50]:
  if not isinstance(rec,dict):continue
  missing=[f for f in _DEEP_FIELDS if not rec.get(f)]
  rows.append({'title':_clean(rec.get('title')) or 'untitled','missing':missing,'complete':not missing})
 complete=all(x['complete'] for x in rows) and bool(rows)
 return _result('green' if complete else 'yellow','food_security_testable_validation',system='food_security_testable',recipes=rows,complete=complete,certifies=False,note='structure validation only; not safety certification or real-world proof')

def run_all_tests():
 checks=[];c=food_security_testable_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in FOOD_SECURITY_TESTABLE_SCENARIOS}=={'food_records', 'food_access'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=food_security_testable_team_plan("pantry_rotation","x",[{"label":"other","role":"stock_count_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"count_stock","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=food_security_testable_simulation_plan(p,events=[{"label":"e","kind":'expired_food_found'}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=food_security_testable_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=food_security_testable_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=food_security_testable_team_plan("pantry_rotation","x",[{"label":"r","role":"pantry_rotation_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"plan_pantry_rotation","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
