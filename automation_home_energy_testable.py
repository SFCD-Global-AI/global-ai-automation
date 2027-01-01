"""Home energy testable categories (plan / simulation only).

Refinement queue: Appliance schedule/shade/standby/solar-question saving plans and meter/bill/outage/battery records; saving and records strictly apart, never electrical/gas repair/install/disconnect/contract. Domains energy_saving and energy_records kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: repair electrical/gas systems; install solar/batteries; disconnect supply; sign tariff contracts; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1767.0"
__all__=['HOME_ENERGY_TESTABLE_ROLES', 'HOME_ENERGY_TESTABLE_SCENARIOS', 'HOME_ENERGY_TESTABLE_TASK_KINDS', 'home_energy_testable_catalog', 'home_energy_testable_team_plan', 'home_energy_testable_simulation_plan', 'home_energy_testable_safety_gate_plan', 'home_energy_testable_draft_plan', 'run_all_tests', 'build_home_energy_testable', 'validate_feedback_submission', 'energy_saving_plan', 'meter_reading_log']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
HOME_ENERGY_TESTABLE_SCENARIOS=({'scenario': 'appliance_schedule', 'domain': 'energy_saving', 'label': 'Appliance schedule draft', 'first_human_action': 'owner declares appliance labels'}, {'scenario': 'shade_ventilation', 'domain': 'energy_saving', 'label': 'Shade and ventilation checklist', 'first_human_action': 'owner declares room labels'}, {'scenario': 'standby_labels', 'domain': 'energy_saving', 'label': 'Standby label checklist', 'first_human_action': 'owner declares device labels'}, {'scenario': 'solar_readiness', 'domain': 'energy_saving', 'label': 'Solar readiness question draft', 'first_human_action': 'owner names qualified installer'}, {'scenario': 'meter_reading_log', 'domain': 'energy_records', 'label': 'Meter reading log draft', 'first_human_action': 'owner declares readings'}, {'scenario': 'bill_label_check', 'domain': 'energy_records', 'label': 'Bill label checklist', 'first_human_action': 'owner declares bill labels'}, {'scenario': 'outage_log', 'domain': 'energy_records', 'label': 'Outage observation log', 'first_human_action': 'owner declares outage labels'}, {'scenario': 'battery_labels', 'domain': 'energy_records', 'label': 'Battery label checklist', 'first_human_action': 'owner declares battery labels'})
HOME_ENERGY_TESTABLE_ROLES=({'role': 'appliance_schedule_assistant', 'domain': 'energy_saving', 'label': 'Appliance schedule draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'shade_ventilation_assistant', 'domain': 'energy_saving', 'label': 'Shade and ventilation checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'standby_labels_assistant', 'domain': 'energy_saving', 'label': 'Standby label checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'solar_readiness_assistant', 'domain': 'energy_saving', 'label': 'Solar readiness question draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'meter_reading_log_assistant', 'domain': 'energy_records', 'label': 'Meter reading log draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'bill_label_check_assistant', 'domain': 'energy_records', 'label': 'Bill label checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'outage_log_assistant', 'domain': 'energy_records', 'label': 'Outage observation log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'battery_labels_assistant', 'domain': 'energy_records', 'label': 'Battery label checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'energy_log_assistant', 'domain': 'both', 'label': 'Home energy testable categories log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'energy_relay_assistant', 'domain': 'both', 'label': 'Home energy testable categories relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
HOME_ENERGY_TESTABLE_TASK_KINDS=({'kind': 'draft_appliance_schedule', 'risk': 'yellow', 'domain': 'energy_saving', 'roles': ['appliance_schedule_assistant']}, {'kind': 'plan_shade_ventilation', 'risk': 'green', 'domain': 'energy_saving', 'roles': ['shade_ventilation_assistant']}, {'kind': 'plan_standby_labels', 'risk': 'green', 'domain': 'energy_saving', 'roles': ['standby_labels_assistant']}, {'kind': 'draft_solar_readiness_questions', 'risk': 'yellow', 'domain': 'energy_saving', 'roles': ['solar_readiness_assistant']}, {'kind': 'draft_meter_reading_log', 'risk': 'yellow', 'domain': 'energy_records', 'roles': ['meter_reading_log_assistant']}, {'kind': 'plan_bill_label_check', 'risk': 'yellow', 'domain': 'energy_records', 'roles': ['bill_label_check_assistant']}, {'kind': 'draft_outage_log', 'risk': 'yellow', 'domain': 'energy_records', 'roles': ['outage_log_assistant']}, {'kind': 'plan_battery_labels', 'risk': 'yellow', 'domain': 'energy_records', 'roles': ['battery_labels_assistant']}, {'kind': 'energy_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['energy_log_assistant', 'energy_relay_assistant']}, {'kind': 'repair_electrical_or_gas', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed professional only'}, {'kind': 'install_solar_or_battery', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'qualified installer only'}, {'kind': 'disconnect_supply', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'utility/authorized professional only'}, {'kind': 'decide_tariff_contract', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner only'})
_NEVER=['repair electrical/gas systems', 'install solar/batteries', 'disconnect supply', 'sign tariff contracts', 'buy/sell/pay/send/delete']
_EVENTS={'gas_smell_or_spark': ('red', 'leave area if unsafe; call emergency/utility official number'), 'meter_damaged': ('red', 'do not touch; utility/licensed professional inspects'), 'bill_unknown_charge': ('yellow', 'owner contacts utility through official channel')}
_GATE_REQUIRED=('owner_named', 'labels_only', 'meter_human_read', 'official_utility_source', 'no_account_credentials', 'appliances_declared', 'professional_named_for_install', 'owner_approved')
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
def home_energy_testable_catalog():return _result("green","catalog",system="home_energy_testable",system_label="Home energy testable categories (plan/simulation)",roles=[dict(r) for r in HOME_ENERGY_TESTABLE_ROLES],scenarios=[dict(s) for s in HOME_ENERGY_TESTABLE_SCENARIOS],task_kinds=[dict(t) for t in HOME_ENERGY_TESTABLE_TASK_KINDS],cli="automation-toolkit home-energy-testable",doc="HOME_ENERGY_TESTABLE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def home_energy_testable_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in HOME_ENERGY_TESTABLE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="home_energy_testable",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in HOME_ENERGY_TESTABLE_ROLES}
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
 by={t["kind"]:t for t in HOME_ENERGY_TESTABLE_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in HOME_ENERGY_TESTABLE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in HOME_ENERGY_TESTABLE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in HOME_ENERGY_TESTABLE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"home_energy_testable","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def home_energy_testable_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="home_energy_testable" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="home_energy_testable",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="home_energy_testable",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def home_energy_testable_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="home_energy_testable",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="home_energy_testable",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def home_energy_testable_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="home_energy_testable",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="home_energy_testable",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return home_energy_testable_team_plan("appliance_schedule","local exemplo",[{"label":"helper 1","role":"appliance_schedule_assistant","zone_label":"zona 1"},{"label":"log 1","role":"energy_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_appliance_schedule","zone_label":"zona 1"},{"label":"registrar","kind":"energy_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"repair_electrical_or_gas","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


def energy_saving_plan(appliance_labels=None):
 r=_guard(appliance_labels)
 if r:return r
 labels=[_clean(x) for x in appliance_labels or [] if isinstance(x,str) and _clean(x)][:30]
 if not labels:return _result('yellow','verify',system='home_energy_testable',detail='declared appliance labels required',never=list(_NEVER))
 rows=[{'appliance_label':x,'draft_actions':['owner checks manual','avoid peak label if owner chooses','check standby label'],'zone':'yellow'} for x in labels]
 return _result('green','energy_saving_draft',system='home_energy_testable',rows=rows,controls_appliances=False,guarantees_savings=False,note='owner decides schedule; no savings promise')
def meter_reading_log(readings=None):
 r=_guard(readings)
 if r:return r
 if not isinstance(readings,list) or len(readings)<2:return _result('yellow','verify',system='home_energy_testable',detail='two declared readings required',never=list(_NEVER))
 rows=[];verify=[];prev=None
 for rec in readings[:100]:
  if not isinstance(rec,dict):continue
  label=_clean(rec.get('label'));value=_num(rec.get('reading'))
  if not label or value is None or value<0:verify.append('invalid reading record');continue
  delta=None if prev is None else round(value-prev,3)
  if delta is not None and delta<0:verify.append(f'reading decreased at {label}; owner/utility verifies')
  rows.append({'label':label,'reading':value,'delta_from_previous':delta});prev=value
 return _result('yellow' if verify else 'green','meter_reading_log',system='home_energy_testable',rows=rows,verify=verify,decides_bill=False,note='arithmetic log only; utility/owner decides billing')

def run_all_tests():
 checks=[];c=home_energy_testable_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in HOME_ENERGY_TESTABLE_SCENARIOS}=={'energy_saving', 'energy_records'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=home_energy_testable_team_plan("appliance_schedule","x",[{"label":"other","role":"meter_reading_log_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"draft_meter_reading_log","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=home_energy_testable_simulation_plan(p,events=[{"label":"e","kind":'gas_smell_or_spark'}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=home_energy_testable_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=home_energy_testable_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=home_energy_testable_team_plan("appliance_schedule","x",[{"label":"r","role":"appliance_schedule_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_appliance_schedule","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
