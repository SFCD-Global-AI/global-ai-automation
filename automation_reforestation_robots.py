"""Reforestation / planting robots (plan / simulation only).

Owner queue increment 43: native planting and forest monitoring kept strictly apart; named forester/ecologist decides species, site and permits. Domains planting and monitoring
kept strictly apart. Plan/checklist/draft only; a named
responsible person is always in charge. Never: command a real robot/drone; spray herbicide/pesticide; cut/burn vegetation; choose species/site; introduce non-native species; handle wildlife.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1732.0"
__all__=["REFORESTATION_ROLES","REFORESTATION_SCENARIOS","REFORESTATION_TASK_KINDS","reforestation_catalog","reforestation_team_plan","reforestation_simulation_plan","reforestation_safety_gate_plan","reforestation_draft_plan","run_all_tests"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
REFORESTATION_SCENARIOS=({'scenario': 'native_seedling_planting', 'domain': 'planting', 'label': 'Native seedling planting (marked rows)', 'first_human_action': 'forester confirms native species, site, season and permits'}, {'scenario': 'direct_seeding_support', 'domain': 'planting', 'label': 'Direct seeding support (marked plots)', 'first_human_action': 'ecologist confirms seed source and invasive-species check'}, {'scenario': 'seedling_watering_support', 'domain': 'planting', 'label': 'Seedling watering support (declared amounts)', 'first_human_action': 'forester confirms water source and amounts'}, {'scenario': 'nursery_seedling_sorting', 'domain': 'planting', 'label': 'Nursery seedling sorting (labels only)', 'first_human_action': 'nursery lead checks seedling health labels'}, {'scenario': 'survival_monitoring_survey', 'domain': 'monitoring', 'label': 'Seedling survival monitoring survey', 'first_human_action': 'ecologist confirms survey plots and method'}, {'scenario': 'forest_cover_survey', 'domain': 'monitoring', 'label': 'Forest cover survey (photo points)', 'first_human_action': 'forester confirms flight/survey permits'}, {'scenario': 'soil_moisture_monitoring', 'domain': 'monitoring', 'label': 'Soil moisture monitoring log', 'first_human_action': 'ecologist confirms sensor points'}, {'scenario': 'wildlife_sign_observation', 'domain': 'monitoring', 'label': 'Wildlife sign observation (no touching)', 'first_human_action': 'ecologist confirms distance and no-disturbance rules'})
REFORESTATION_ROLES=({'role': 'seedling_planter_robot', 'domain': 'planting', 'label': 'Seedling planter (marked rows)', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'seed_sower_robot', 'domain': 'planting', 'label': 'Seed sower (marked plots)', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'watering_support_robot', 'domain': 'planting', 'label': 'Watering support (declared amounts)', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'nursery_sorting_robot', 'domain': 'planting', 'label': 'Nursery sorting assistant (labels)', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'survival_survey_robot', 'domain': 'monitoring', 'label': 'Survival survey robot', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'forest_cover_survey_robot', 'domain': 'monitoring', 'label': 'Forest cover survey (licensed pilot if aerial)', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'soil_sensor_carrier', 'domain': 'monitoring', 'label': 'Soil sensor carrier', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'wildlife_observation_robot', 'domain': 'monitoring', 'label': 'Wildlife sign observation (distance)', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'planting_log_assistant', 'domain': 'both', 'label': 'Planting/monitoring log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'comms_relay_robot', 'domain': 'both', 'label': 'Communication relay robot', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
REFORESTATION_TASK_KINDS=({'kind': 'plant_seedlings', 'risk': 'yellow', 'domain': 'planting', 'roles': ['seedling_planter_robot']}, {'kind': 'sow_seeds', 'risk': 'yellow', 'domain': 'planting', 'roles': ['seed_sower_robot']}, {'kind': 'water_seedlings', 'risk': 'yellow', 'domain': 'planting', 'roles': ['watering_support_robot']}, {'kind': 'sort_seedlings', 'risk': 'green', 'domain': 'planting', 'roles': ['nursery_sorting_robot']}, {'kind': 'survey_survival', 'risk': 'yellow', 'domain': 'monitoring', 'roles': ['survival_survey_robot']}, {'kind': 'survey_forest_cover', 'risk': 'yellow', 'domain': 'monitoring', 'roles': ['forest_cover_survey_robot']}, {'kind': 'log_soil_moisture', 'risk': 'green', 'domain': 'monitoring', 'roles': ['soil_sensor_carrier']}, {'kind': 'observe_wildlife_signs', 'risk': 'yellow', 'domain': 'monitoring', 'roles': ['wildlife_observation_robot']}, {'kind': 'planting_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['planting_log_assistant', 'comms_relay_robot']}, {'kind': 'spray_herbicide_pesticide', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed applicator/forester only; never by plan'}, {'kind': 'cut_or_burn_vegetation', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'forester/fire authority permit only'}, {'kind': 'choose_species_or_site', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'named forester/ecologist'}, {'kind': 'introduce_non_native_species', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'ecologist + environmental authority'}, {'kind': 'handle_wildlife', 'risk': 'red', 'domain': 'monitoring', 'roles': [], 'professional': 'licensed wildlife team'}, {'kind': 'operate_chainsaw_heavy_machinery', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed operator'}, {'kind': 'enter_protected_area_without_permit', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'environmental authority permit'}, {'kind': 'diagnose_tree_disease', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'named forester/plant pathologist'})
_NEVER=['command a real robot/drone', 'spray herbicide/pesticide', 'cut/burn vegetation', 'choose species/site', 'introduce non-native species', 'handle wildlife', 'operate chainsaw/heavy machinery', 'enter protected area without permit', 'diagnose tree disease', 'mix planting and monitoring domains', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'fire_or_smoke': ('red', 'stop, clear area, call fire authority'), 'wildlife_close': ('red', 'stop, keep distance, ecologist decides'), 'protected_species_found': ('red', 'stop work in plot, ecologist/authority decides'), 'severe_weather': ('red', 'stop planting/survey, forester decides'), 'invasive_species_suspected': ('yellow', 'flag label only; ecologist verifies'), 'seedling_damage': ('yellow', 'flag label; nursery lead checks'), 'water_shortage': ('yellow', 'pause watering plan, forester re-plans')}
_GATE_REQUIRED=('forester_ecologist_named', 'native_species_and_site_approved', 'permits_and_protected_area_checks', 'invasive_species_check', 'water_source_confirmed', 'wildlife_distance_rules', 'physical_estop', 'manufacturer_adapter_certified', 'fire_emergency_plan', 'insurance_and_local_law')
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
  if _SECRET_RE.search(t):return _result("red","refused",detail="secret refused, never echoed",never=_NEVER)
  if t.strip() and not _decision.robust_refusal_check(t).get("allowed",False):return _result("red","refused",detail="dangerous request refused",never=_NEVER)
def _clean(v):return str(v).strip()[:120] if isinstance(v,str) else ""
def _num(v):return float(v) if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) else None
def _hash(p):return hashlib.sha256(json.dumps(p,sort_keys=True,default=str).encode()).hexdigest()
def reforestation_catalog():return _result("green","catalog",system="reforestation",system_label="Reforestation / planting robots (plan/simulation)",roles=[dict(r) for r in REFORESTATION_ROLES],scenarios=[dict(s) for s in REFORESTATION_SCENARIOS],task_kinds=[dict(t) for t in REFORESTATION_TASK_KINDS],cli="automation-toolkit reforestation-robots",doc="REFORESTATION_ROBOTS.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def reforestation_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in REFORESTATION_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="reforestation",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in REFORESTATION_ROLES}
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
 by={t["kind"]:t for t in REFORESTATION_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in REFORESTATION_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in REFORESTATION_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in REFORESTATION_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"reforestation","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def reforestation_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="reforestation" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="reforestation",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="reforestation",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def reforestation_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="reforestation",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="reforestation",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def reforestation_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="reforestation",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="reforestation",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return reforestation_team_plan("native_seedling_planting","area exemplo",[{"label":"helper 1","role":"seedling_planter_robot","zone_label":"zona 1"},{"label":"log 1","role":"planting_log_assistant","zone_label":"base"}],[{"label":"plantar mudas","kind":"plant_seedlings","zone_label":"zona 1"},{"label":"registrar contagem","kind":"planting_count_log","zone_label":"base","depends_on":["plantar mudas"]},{"label":"pulverizar","kind":"spray_herbicide_pesticide","zone_label":"zona 1","depends_on":["plantar mudas"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)
def run_all_tests():
 checks=[];c=reforestation_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in REFORESTATION_SCENARIOS}=={"planting","monitoring"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=reforestation_team_plan("native_seedling_planting","x",[{"label":"other","role":"survival_survey_robot","zone_label":"zona 1"}],[{"label":"t","kind":"survey_survival","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=reforestation_simulation_plan(p,events=[{"label":"e","kind":"fire_or_smoke"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=reforestation_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=reforestation_draft_plan([{"material_label":"mudas nativas rotuladas","quantity":120,"unit_label":"mudas","zone_label":"talhao 1","destination_label":"plantio aprovado","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["mudas"]==120)
 refused=reforestation_team_plan("native_seedling_planting","x",[{"label":"r","role":"seedling_planter_robot","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"plant_seedlings","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
