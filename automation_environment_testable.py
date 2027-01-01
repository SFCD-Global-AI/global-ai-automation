"""Environment testable categories (plan / simulation only).

Refinement queue: Waste/recycling/water/leak plans and tree/bird/rain/cleanup observation; waste-water and nature observation strictly apart, never hazardous waste/burning/wildlife/polluted water. Domains waste_water and nature_observation kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: handle hazardous/medical waste; burn waste; touch/feed wildlife; enter polluted/flood water; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1768.0"
__all__=['ENVIRONMENT_TESTABLE_ROLES', 'ENVIRONMENT_TESTABLE_SCENARIOS', 'ENVIRONMENT_TESTABLE_TASK_KINDS', 'environment_testable_catalog', 'environment_testable_team_plan', 'environment_testable_simulation_plan', 'environment_testable_safety_gate_plan', 'environment_testable_draft_plan', 'run_all_tests', 'build_environment_testable', 'validate_feedback_submission', 'waste_sorting_plan', 'rain_gauge_log']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
ENVIRONMENT_TESTABLE_SCENARIOS=({'scenario': 'waste_sorting', 'domain': 'waste_water', 'label': 'Waste sorting label plan', 'first_human_action': 'official local rules named'}, {'scenario': 'recycling_labels', 'domain': 'waste_water', 'label': 'Recycling label checklist', 'first_human_action': 'owner declares material labels'}, {'scenario': 'water_saving', 'domain': 'waste_water', 'label': 'Water-saving checklist', 'first_human_action': 'owner declares fixture labels'}, {'scenario': 'leak_observation', 'domain': 'waste_water', 'label': 'Leak observation log draft', 'first_human_action': 'owner declares location labels'}, {'scenario': 'tree_observation', 'domain': 'nature_observation', 'label': 'Tree observation log', 'first_human_action': 'observer declares tree labels'}, {'scenario': 'bird_observation', 'domain': 'nature_observation', 'label': 'Bird observation log', 'first_human_action': 'observer declares labels'}, {'scenario': 'rain_gauge_log', 'domain': 'nature_observation', 'label': 'Rain gauge log draft', 'first_human_action': 'observer declares readings'}, {'scenario': 'cleanup_plan', 'domain': 'nature_observation', 'label': 'Community cleanup plan draft', 'first_human_action': 'organizer names responsible person'})
ENVIRONMENT_TESTABLE_ROLES=({'role': 'waste_sorting_assistant', 'domain': 'waste_water', 'label': 'Waste sorting label plan assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'recycling_labels_assistant', 'domain': 'waste_water', 'label': 'Recycling label checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'water_saving_assistant', 'domain': 'waste_water', 'label': 'Water-saving checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'leak_observation_assistant', 'domain': 'waste_water', 'label': 'Leak observation log draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'tree_observation_assistant', 'domain': 'nature_observation', 'label': 'Tree observation log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'bird_observation_assistant', 'domain': 'nature_observation', 'label': 'Bird observation log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'rain_gauge_log_assistant', 'domain': 'nature_observation', 'label': 'Rain gauge log draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'cleanup_plan_assistant', 'domain': 'nature_observation', 'label': 'Community cleanup plan draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'environment_log_assistant', 'domain': 'both', 'label': 'Environment testable categories log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'environment_relay_assistant', 'domain': 'both', 'label': 'Environment testable categories relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
ENVIRONMENT_TESTABLE_TASK_KINDS=({'kind': 'plan_waste_sorting', 'risk': 'yellow', 'domain': 'waste_water', 'roles': ['waste_sorting_assistant']}, {'kind': 'plan_recycling_labels', 'risk': 'green', 'domain': 'waste_water', 'roles': ['recycling_labels_assistant']}, {'kind': 'plan_water_saving', 'risk': 'green', 'domain': 'waste_water', 'roles': ['water_saving_assistant']}, {'kind': 'draft_leak_observation', 'risk': 'yellow', 'domain': 'waste_water', 'roles': ['leak_observation_assistant']}, {'kind': 'draft_tree_observation', 'risk': 'green', 'domain': 'nature_observation', 'roles': ['tree_observation_assistant']}, {'kind': 'draft_bird_observation', 'risk': 'green', 'domain': 'nature_observation', 'roles': ['bird_observation_assistant']}, {'kind': 'draft_rain_gauge_log', 'risk': 'green', 'domain': 'nature_observation', 'roles': ['rain_gauge_log_assistant']}, {'kind': 'draft_cleanup_plan', 'risk': 'yellow', 'domain': 'nature_observation', 'roles': ['cleanup_plan_assistant']}, {'kind': 'environment_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['environment_log_assistant', 'environment_relay_assistant']}, {'kind': 'handle_hazardous_waste', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed service/authority only'}, {'kind': 'burn_waste', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never in this plan; authority/law decides'}, {'kind': 'touch_wildlife', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'qualified wildlife professional only'}, {'kind': 'enter_polluted_water', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'authority/professional only'})
_NEVER=['handle hazardous/medical waste', 'burn waste', 'touch/feed wildlife', 'enter polluted/flood water', 'buy/sell/pay/send/delete']
_EVENTS={'hazardous_waste_found': ('red', 'do not touch; call official local service'), 'injured_wildlife': ('red', 'keep distance; qualified wildlife service decides'), 'floodwater_present': ('red', 'stay out; follow official guidance')}
_GATE_REQUIRED=('official_local_rules', 'responsible_person_named', 'labels_only', 'gloves_and_tools_declared', 'hazardous_items_excluded', 'wildlife_distance', 'water_safety_checked', 'owner_approved')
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
def environment_testable_catalog():return _result("green","catalog",system="environment_testable",system_label="Environment testable categories (plan/simulation)",roles=[dict(r) for r in ENVIRONMENT_TESTABLE_ROLES],scenarios=[dict(s) for s in ENVIRONMENT_TESTABLE_SCENARIOS],task_kinds=[dict(t) for t in ENVIRONMENT_TESTABLE_TASK_KINDS],cli="automation-toolkit environment-testable",doc="ENVIRONMENT_TESTABLE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def environment_testable_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in ENVIRONMENT_TESTABLE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="environment_testable",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in ENVIRONMENT_TESTABLE_ROLES}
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
 by={t["kind"]:t for t in ENVIRONMENT_TESTABLE_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in ENVIRONMENT_TESTABLE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in ENVIRONMENT_TESTABLE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in ENVIRONMENT_TESTABLE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"environment_testable","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def environment_testable_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="environment_testable" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="environment_testable",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="environment_testable",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def environment_testable_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="environment_testable",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="environment_testable",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def environment_testable_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="environment_testable",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="environment_testable",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return environment_testable_team_plan("waste_sorting","local exemplo",[{"label":"helper 1","role":"waste_sorting_assistant","zone_label":"zona 1"},{"label":"log 1","role":"environment_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"plan_waste_sorting","zone_label":"zona 1"},{"label":"registrar","kind":"environment_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"handle_hazardous_waste","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


def waste_sorting_plan(material_labels=None,official_source=''):
 r=_guard(material_labels,official_source)
 if r:return r
 if not _clean(official_source).lower().startswith('official:'):return _result('yellow','verify',system='environment_testable',detail='official: local rules source required',never=list(_NEVER))
 labels=[_clean(x) for x in material_labels or [] if isinstance(x,str) and _clean(x)][:50]
 rows=[]
 for x in labels:
  hazardous=any(k in x.lower() for k in ('battery','chemical','medical','oil','paint','asbestos'))
  rows.append({'material_label':x,'zone':'red' if hazardous else 'yellow','action':'do not touch; official hazardous service' if hazardous else 'owner sorts by official local rules'})
 return _result('red' if any(x['zone']=='red' for x in rows) else 'green','waste_sorting_draft',system='environment_testable',rows=rows,official_source=_clean(official_source),handles_waste=False,note='label plan only; local authority rules decide')
def rain_gauge_log(readings=None):
 r=_guard(readings)
 if r:return r
 if not isinstance(readings,list) or not readings:return _result('yellow','verify',system='environment_testable',detail='declared readings required',never=list(_NEVER))
 rows=[];verify=[];total=0
 for rec in readings[:100]:
  if not isinstance(rec,dict):continue
  label=_clean(rec.get('label'));value=_num(rec.get('millimeters'))
  if not label or value is None or value<0:verify.append('invalid rain record');continue
  total+=value;rows.append({'label':label,'millimeters':value})
 return _result('yellow' if verify else 'green','rain_gauge_log',system='environment_testable',rows=rows,total_millimeters=round(total,3),verify=verify,predicts_weather=False,note='observation log only; official weather service forecasts/alerts')

def run_all_tests():
 checks=[];c=environment_testable_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in ENVIRONMENT_TESTABLE_SCENARIOS}=={'waste_water', 'nature_observation'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=environment_testable_team_plan("waste_sorting","x",[{"label":"other","role":"tree_observation_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"draft_tree_observation","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=environment_testable_simulation_plan(p,events=[{"label":"e","kind":'hazardous_waste_found'}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=environment_testable_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=environment_testable_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=environment_testable_team_plan("waste_sorting","x",[{"label":"r","role":"waste_sorting_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"plan_waste_sorting","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
