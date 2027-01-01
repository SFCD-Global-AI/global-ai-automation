"""Bakeries assistant (plan / simulation only).

Owner queue increment 49: Baker/manager decides allergens and food safety; expired ingredients, oven/gas repair, unattended oven, payments and customer data stay human/professional. Smoke or allergic reaction stops plan for emergency services. Domains production and counter kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: decide allergen safety; use expired ingredients; repair oven/gas/electrical; operate oven unattended; pay suppliers; collect customer personal data; change food-safety limits; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1738.0"
__all__=["BAKERIES_ROLES","BAKERIES_SCENARIOS","BAKERIES_TASK_KINDS","bakeries_catalog","bakeries_team_plan","bakeries_simulation_plan","bakeries_safety_gate_plan","bakeries_draft_plan","run_all_tests"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
BAKERIES_SCENARIOS=({'scenario': 'dough_schedule_draft', 'domain': 'production', 'label': 'Dough schedule draft', 'first_human_action': 'baker approves schedule'}, {'scenario': 'proofing_log_declared', 'domain': 'production', 'label': 'Declared proofing log', 'first_human_action': 'baker checks dough in person'}, {'scenario': 'oven_batch_labels', 'domain': 'production', 'label': 'Oven batch labels', 'first_human_action': 'baker confirms batch labels'}, {'scenario': 'ingredient_stock_log', 'domain': 'production', 'label': 'Ingredient stock log', 'first_human_action': 'baker checks stock labels'}, {'scenario': 'display_allergen_labels', 'domain': 'counter', 'label': 'Display allergen labels review', 'first_human_action': 'named baker/manager confirms allergens'}, {'scenario': 'preorder_labels', 'domain': 'counter', 'label': 'Preorder labels checklist', 'first_human_action': 'manager confirms preorder labels'}, {'scenario': 'waste_log', 'domain': 'counter', 'label': 'Waste log labels', 'first_human_action': 'manager reviews waste labels'}, {'scenario': 'counter_cleaning_schedule', 'domain': 'counter', 'label': 'Counter cleaning schedule', 'first_human_action': 'manager approves schedule'})
BAKERIES_ROLES=({'role': 'dough_schedule_assistant', 'domain': 'production', 'label': 'Dough schedule assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'proofing_log_assistant', 'domain': 'production', 'label': 'Proofing log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'oven_batch_assistant', 'domain': 'production', 'label': 'Oven batch assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'ingredient_stock_assistant', 'domain': 'production', 'label': 'Ingredient stock assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'display_label_assistant', 'domain': 'counter', 'label': 'Display label assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'preorder_assistant', 'domain': 'counter', 'label': 'Preorder assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'waste_log_assistant', 'domain': 'counter', 'label': 'Waste log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'counter_cleaning_assistant', 'domain': 'counter', 'label': 'Counter cleaning assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'bakery_log_assistant', 'domain': 'both', 'label': 'Bakery log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'bakery_relay_assistant', 'domain': 'both', 'label': 'Bakery relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
BAKERIES_TASK_KINDS=({'kind': 'draft_dough_schedule', 'risk': 'green', 'domain': 'production', 'roles': ['dough_schedule_assistant']}, {'kind': 'log_declared_proofing', 'risk': 'yellow', 'domain': 'production', 'roles': ['proofing_log_assistant']}, {'kind': 'label_oven_batches', 'risk': 'green', 'domain': 'production', 'roles': ['oven_batch_assistant']}, {'kind': 'log_ingredient_stock', 'risk': 'yellow', 'domain': 'production', 'roles': ['ingredient_stock_assistant']}, {'kind': 'review_display_allergens', 'risk': 'yellow', 'domain': 'counter', 'roles': ['display_label_assistant']}, {'kind': 'check_preorder_labels', 'risk': 'green', 'domain': 'counter', 'roles': ['preorder_assistant']}, {'kind': 'log_waste', 'risk': 'green', 'domain': 'counter', 'roles': ['waste_log_assistant']}, {'kind': 'plan_counter_cleaning', 'risk': 'green', 'domain': 'counter', 'roles': ['counter_cleaning_assistant']}, {'kind': 'bakery_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['bakery_log_assistant', 'bakery_relay_assistant']}, {'kind': 'decide_allergen_safety', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'named baker/manager; never guess allergens'}, {'kind': 'use_expired_ingredients', 'risk': 'red', 'domain': 'production', 'roles': [], 'professional': 'never; baker discards per food-safety rules'}, {'kind': 'repair_oven_gas_electrical', 'risk': 'red', 'domain': 'production', 'roles': [], 'professional': 'licensed professional'}, {'kind': 'operate_oven_unattended', 'risk': 'red', 'domain': 'production', 'roles': [], 'professional': 'trained baker present'}, {'kind': 'pay_suppliers', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner in own bank only'}, {'kind': 'collect_customer_data', 'risk': 'red', 'domain': 'counter', 'roles': [], 'professional': 'consent and privacy law; labels only here'}, {'kind': 'change_food_safety_limits', 'risk': 'red', 'domain': 'production', 'roles': [], 'professional': 'official food-safety authority/baker'})
_NEVER=['decide allergen safety', 'use expired ingredients', 'repair oven/gas/electrical', 'operate oven unattended', 'pay suppliers', 'collect customer personal data', 'change food-safety limits', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'oven_smoke': ('red', 'evacuate and call emergency services'), 'allergic_reaction': ('red', 'call emergency services now'), 'expired_ingredient_found': ('yellow', 'separate and baker decides discard'), 'gas_smell': ('red', 'evacuate and call emergency/utility'), 'flour_dust_heavy': ('yellow', 'stop and follow workplace safety guidance')}
_GATE_REQUIRED=('baker_named_and_approved', 'manager_named', 'allergen_labels_checked_by_baker', 'expiry_dates_checked_in_person', 'official_food_safety_source', 'oven_safety_checked', 'cleaning_products_labelled', 'customer_privacy_checked', 'emergency_plan_checked', 'local_law_checked')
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
def bakeries_catalog():return _result("green","catalog",system="bakeries",system_label="Bakeries assistant (plan/simulation)",roles=[dict(r) for r in BAKERIES_ROLES],scenarios=[dict(s) for s in BAKERIES_SCENARIOS],task_kinds=[dict(t) for t in BAKERIES_TASK_KINDS],cli="automation-toolkit bakeries",doc="BAKERIES.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def bakeries_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in BAKERIES_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="bakeries",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in BAKERIES_ROLES}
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
 by={t["kind"]:t for t in BAKERIES_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in BAKERIES_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in BAKERIES_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in BAKERIES_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"bakeries","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def bakeries_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="bakeries" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="bakeries",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="bakeries",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def bakeries_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="bakeries",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="bakeries",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def bakeries_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="bakeries",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="bakeries",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return bakeries_team_plan("dough_schedule_draft","local exemplo",[{"label":"helper 1","role":"dough_schedule_assistant","zone_label":"zona 1"},{"label":"log 1","role":"bakery_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_dough_schedule","zone_label":"zona 1"},{"label":"registrar","kind":"bakery_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"decide_allergen_safety","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

def run_all_tests():
 checks=[];c=bakeries_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in BAKERIES_SCENARIOS}=={"production","counter"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=bakeries_team_plan("dough_schedule_draft","x",[{"label":"other","role":"display_label_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"review_display_allergens","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=bakeries_simulation_plan(p,events=[{"label":"e","kind":"oven_smoke"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=bakeries_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=bakeries_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=bakeries_team_plan("dough_schedule_draft","x",[{"label":"r","role":"dough_schedule_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_dough_schedule","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
