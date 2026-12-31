"""Infrastructure inspection robots (plan / simulation only).

Owner queue increment 42: bridges/tunnels and power plants,
kept strictly apart. Robots only plan visual/sensor survey,
flag anomalies for licensed engineers and log labels; a named
licensed engineer/operator is always responsible. It never
commands a real robot/drone, climbs, enters confined spaces,
repairs structure/electrics, switches power, operates a plant,
dam, turbine or reactor, closes roads/tunnels, rescues people
or handles hazardous/radiation material. Those are red tasks
for licensed engineers, plant operators and emergency services.
Crack/gas/flood/electrical/radiation/traffic alarms stop plan.
No real inspection robot has run this project; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1731.0"
__all__=["INFRASTRUCTURE_INSPECTION_ROLES","INFRASTRUCTURE_INSPECTION_SCENARIOS","INFRASTRUCTURE_INSPECTION_TASK_KINDS","infrastructure_inspection_robots_catalog","infrastructure_inspection_team_plan","infrastructure_inspection_simulation_plan","infrastructure_inspection_safety_gate_plan","infrastructure_inspection_findings_draft_plan","run_all_tests"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False,"repairs_infrastructure":False,"operates_power_plant":False,"enters_confined_space":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
INFRASTRUCTURE_INSPECTION_SCENARIOS=(
 {"scenario":"bridge_deck_visual_survey","domain":"bridge_tunnel","label":"Bridge deck visual survey (closed/mapped lane)","first_human_action":"licensed bridge engineer confirms closure/permit, traffic plan and survey zones"},
 {"scenario":"bridge_underdeck_survey","domain":"bridge_tunnel","label":"Bridge underdeck survey (no climbing by plan)","first_human_action":"engineer confirms access platform/boat, fall protection and exclusion zone"},
 {"scenario":"tunnel_wall_survey","domain":"bridge_tunnel","label":"Tunnel wall/ceiling survey (ventilation checked)","first_human_action":"tunnel operator confirms ventilation, gas checks, traffic closure and escape route"},
 {"scenario":"tunnel_drainage_survey","domain":"bridge_tunnel","label":"Tunnel drainage survey (surface labels only)","first_human_action":"operator confirms water/electrical isolation and no confined-space entry"},
 {"scenario":"power_plant_yard_survey","domain":"power_plant","label":"Power plant yard survey (outside restricted zones)","first_human_action":"plant operator confirms restricted zones, permits and electrical clearances"},
 {"scenario":"substation_visual_survey","domain":"power_plant","label":"Substation visual survey (outside fence/clearance)","first_human_action":"licensed electrical operator confirms clearance; no switching by plan"},
 {"scenario":"dam_face_survey","domain":"power_plant","label":"Dam face survey (no gate operation)","first_human_action":"dam engineer confirms water/release status and exclusion zones"},
 {"scenario":"cooling_tower_survey","domain":"power_plant","label":"Cooling tower exterior survey (no entry/climb)","first_human_action":"plant operator confirms plume, wind, biological and fall hazards"},
)
INFRASTRUCTURE_INSPECTION_ROLES=(
 {"role":"bridge_deck_survey_robot","domain":"bridge_tunnel","label":"Bridge deck survey robot (mapped closed lane)","does":["planned visual survey sequence","anomaly label log"],"human_does":["engineer judges defects","traffic closure decisions"],"zone":"closed bridge lane","planning_speed_kmh":3,"planning_payload_kg":20},
 {"role":"underdeck_camera_robot","domain":"bridge_tunnel","label":"Underdeck camera robot (platform/boat support)","does":["planned camera positions","image label log"],"human_does":["access, fall protection, defect judgment"],"zone":"underdeck exclusion zone","planning_speed_kmh":1,"planning_payload_kg":10},
 {"role":"tunnel_wall_survey_robot","domain":"bridge_tunnel","label":"Tunnel wall survey robot (ventilation checked)","does":["planned wall/ceiling survey","crack/leak label flags"],"human_does":["gas/ventilation/traffic decisions"],"zone":"closed tunnel lane","planning_speed_kmh":3,"planning_payload_kg":20},
 {"role":"tunnel_drainage_camera","domain":"bridge_tunnel","label":"Tunnel drainage camera (surface only)","does":["planned drain label survey","blockage flags"],"human_does":["cleaning/repair/confined entry decisions"],"zone":"tunnel drainage line","planning_speed_kmh":1,"planning_payload_kg":5},
 {"role":"plant_yard_survey_robot","domain":"power_plant","label":"Plant yard survey robot (permitted zones)","does":["planned yard survey","equipment label log"],"human_does":["operator permits and hazard control"],"zone":"permitted plant yard","planning_speed_kmh":3,"planning_payload_kg":20},
 {"role":"substation_visual_robot","domain":"power_plant","label":"Substation visual robot (outside clearance)","does":["planned visual/thermal label survey","hotspot flags for operator"],"human_does":["electrical switching/repair"],"zone":"outside substation clearance","planning_speed_kmh":2,"planning_payload_kg":10},
 {"role":"dam_face_survey_robot","domain":"power_plant","label":"Dam face survey robot (no gate operation)","does":["planned face survey","seepage/crack label flags"],"human_does":["dam safety/release decisions"],"zone":"dam survey zone","planning_speed_kmh":2,"planning_payload_kg":15},
 {"role":"aerial_survey_support_robot","domain":"both","label":"Aerial survey support (licensed pilot only)","does":["planned photo points","weather/permit checklist"],"human_does":["licensed pilot flies/decides"],"zone":"approved flight zone","planning_speed_kmh":1,"planning_payload_kg":5},
 {"role":"findings_log_assistant","domain":"both","label":"Findings log assistant (labels, no judgment)","does":["sort finding labels","duplicate flags"],"human_does":["engineer severity/repair decisions"],"zone":"base planning point","planning_speed_kmh":1,"planning_payload_kg":2},
 {"role":"comms_relay_robot","domain":"both","label":"Communication relay robot (team labels)","does":["relay status labels","zone completion log"],"human_does":["emergency calls and permits"],"zone":"mapped base point","planning_speed_kmh":2,"planning_payload_kg":5},
)
INFRASTRUCTURE_INSPECTION_TASK_KINDS=(
 {"kind":"bridge_deck_visual_survey","risk":"yellow","domain":"bridge_tunnel","roles":["bridge_deck_survey_robot"]},
 {"kind":"underdeck_camera_survey","risk":"yellow","domain":"bridge_tunnel","roles":["underdeck_camera_robot"]},
 {"kind":"tunnel_wall_survey","risk":"yellow","domain":"bridge_tunnel","roles":["tunnel_wall_survey_robot"]},
 {"kind":"tunnel_drainage_survey","risk":"yellow","domain":"bridge_tunnel","roles":["tunnel_drainage_camera"]},
 {"kind":"plant_yard_survey","risk":"yellow","domain":"power_plant","roles":["plant_yard_survey_robot"]},
 {"kind":"substation_visual_survey","risk":"yellow","domain":"power_plant","roles":["substation_visual_robot"]},
 {"kind":"dam_face_survey","risk":"yellow","domain":"power_plant","roles":["dam_face_survey_robot"]},
 {"kind":"aerial_survey_support_plan","risk":"yellow","domain":"both","roles":["aerial_survey_support_robot"]},
 {"kind":"findings_label_log","risk":"green","domain":"both","roles":["findings_log_assistant","comms_relay_robot"]},
 {"kind":"count_log","risk":"green","domain":"both","roles":["findings_log_assistant","comms_relay_robot"]},
 {"kind":"repair_structure","risk":"red","domain":"both","roles":[],"professional":"licensed structural engineer/contractor"},
 {"kind":"enter_confined_space","risk":"red","domain":"both","roles":[],"professional":"permit confined-space team only; never by plan"},
 {"kind":"climb_structure","risk":"red","domain":"both","roles":[],"professional":"certified rope-access team"},
 {"kind":"switch_or_repair_electrical","risk":"red","domain":"power_plant","roles":[],"professional":"licensed electrical operator"},
 {"kind":"operate_power_plant","risk":"red","domain":"power_plant","roles":[],"professional":"licensed plant operator; never reactor/turbine/gate by plan"},
 {"kind":"close_road_or_tunnel","risk":"red","domain":"bridge_tunnel","roles":[],"professional":"road/tunnel authority and traffic police"},
 {"kind":"rescue_people","risk":"red","domain":"both","roles":[],"professional":"emergency services"},
 {"kind":"handle_hazardous_radiation","risk":"red","domain":"both","roles":[],"professional":"licensed hazmat/radiation team"},
 {"kind":"judge_safety_or_severity","risk":"red","domain":"both","roles":[],"professional":"licensed engineer in charge"},
)
_NEVER=["command a real robot/drone","repair structure or electrics","enter confined spaces or climb","switch power or operate plant/dam/turbine/reactor","close roads/tunnels","rescue people","handle hazardous/radiation material","judge defect severity/safety","mix bridge/tunnel and power-plant domains","record/track/locate people","buy/sell/pay/send/delete","bypass interlocks/estop"]
def _result(l,d,**kw):o=dict(_BASE);o.update(level=l,decision=d);o.update(kw);return o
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
def infrastructure_inspection_robots_catalog():return _result("green","catalog",system="infrastructure_inspection",system_label="Bridge/tunnel + power-plant inspection robots (plan/simulation)",roles=[dict(r) for r in INFRASTRUCTURE_INSPECTION_ROLES],scenarios=[dict(s) for s in INFRASTRUCTURE_INSPECTION_SCENARIOS],task_kinds=[dict(t) for t in INFRASTRUCTURE_INSPECTION_TASK_KINDS],cli="automation-toolkit infrastructure-inspection-robots",doc="INFRASTRUCTURE_INSPECTION_ROBOTS.md",never=list(_NEVER),note="survey planning only; licensed engineer/operator decides; no real robot has run this")
def infrastructure_inspection_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in INFRASTRUCTURE_INSPECTION_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="infrastructure_inspection",detail="known scenario, area, robot, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in INFRASTRUCTURE_INSPECTION_ROLES}
 for rb in robots:
  if not isinstance(rb,dict):verify.append("robot not record");continue
  label,role,zone=_clean(rb.get("label")),_clean(rb.get("role")),_clean(rb.get("zone_label"))
  if not label or label in seen:verify.append("duplicate/empty robot label")
  seen.add(label)
  if role not in role_names:verify.append(f"role {role or '?'} not in inspection system")
  if not zone:verify.append(f"robot {label or '?'} no zone")
  team.append({"label":label,"role":role,"zone_label":zone})
 zones=[x["zone_label"] for x in team if x["zone_label"]];conf=sorted({z for z in zones if zones.count(z)>1})
 if conf:verify.append("two robots same zone")
 by={t["kind"]:t for t in INFRASTRUCTURE_INSPECTION_TASK_KINDS};rows=[];st=set()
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
  if t["risk"]=="red":prof_tasks.append({"label":t["label"],"kind":t["kind"],"professional":t.get("professional"),"assigned_to":None,"note":"professional-only"});continue
  if t["risk"]=="unknown":continue
  wanted=by[t["kind"]]["roles"];m=next((x for x in team if x["role"] in wanted and x["zone_label"]==t["zone_label"]),None)
  if not m:
   m=next((x for x in team if x["role"] in wanted),None)
   if m:verify.append(f"task {t['label']} robot different zone")
  if not m:verify.append(f"task {t['label']} no matching robot")
  else:t["assigned_to"]=m["label"]
 domain=next(s["domain"] for s in INFRASTRUCTURE_INSPECTION_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in INFRASTRUCTURE_INSPECTION_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"robot {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named licensed engineer/operator required")
 if not owner_approved:verify.append("owner/authority has not approved")
 first=next(s["first_human_action"] for s in INFRASTRUCTURE_INSPECTION_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"infrastructure_inspection","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; licensed engineer/operator owns permits, severity and red tasks")
_EVENTS={"major_crack_or_movement":("red","stop, clear zone, licensed engineer assesses"),"gas_alarm":("red","stop/evacuate by operator procedure"),"flooding":("red","stop, clear low zones, operator decides"),"electrical_arc_or_smoke":("red","stop, keep clearance, licensed operator/emergency"),"radiation_alarm":("red","stop/evacuate, licensed radiation team"),"traffic_enters_zone":("red","stop, authority/police control traffic"),"severe_weather":("red","stop survey/flight, engineer/pilot decides"),"anomaly_uncertain":("yellow","flag label only; engineer judges severity"),"battery_low":("yellow","return mapped lane, re-plan"),"obstacle":("yellow","stop, engineer re-maps"),"comms_lost":("red","no comms no motion; operator recovers"),"estop_pressed":("red","team stops/latches; responsible operator resumes"),"telemetry_stale":("red","no fresh telemetry no motion"),"unknown":("yellow","verify with engineer/operator")}
def infrastructure_inspection_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="infrastructure_inspection" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="infrastructure_inspection",detail="inspection team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "robot_surveys_under_engineer" if t.get("assigned_to") else "waiting_no_robot","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,_EVENTS["unknown"]);er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="infrastructure_inspection",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing moved/repaired/operated")
_GATE_REQUIRED=("licensed_engineer_operator_named","permits_and_exclusion_zones","traffic_or_plant_clearances","gas_ventilation_checks_where_needed","electrical_clearance_confirmed","fall_water_hazard_plan","physical_estop","manufacturer_adapter_certified","emergency_plan","insurance_and_local_law")
def infrastructure_inspection_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="infrastructure_inspection",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named licensed engineer/operator required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="infrastructure_inspection",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate certifies/authorizes no repair, entry, switching or plant operation")
def infrastructure_inspection_findings_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="infrastructure_inspection",detail="finding item required",never=list(_NEVER))
 verify=[];rows=[];seen=set();totals={}
 for it in items:
  if not isinstance(it,dict):verify.append("item not record");continue
  mat,unit,zone,dest=_clean(it.get("material_label")),_clean(it.get("unit_label")),_clean(it.get("zone_label")),_clean(it.get("destination_label"));qty=_num(it.get("quantity"));checked=it.get("human_checked") is True;key=(mat.lower(),unit.lower(),zone.lower())
  if not mat or not unit or not zone:verify.append("finding/unit/zone required")
  if not dest:verify.append(f"{mat or '?'} engineer review destination required")
  if key in seen:verify.append(f"duplicate finding {mat}")
  seen.add(key)
  if qty is None or qty<=0:verify.append(f"invalid quantity {mat}");qty=0
  if not checked:verify.append(f"{mat}: engineer checks label before review")
  totals[unit]=totals.get(unit,0)+qty;rows.append({"material_label":mat,"quantity":qty,"unit_label":unit,"zone_label":zone,"destination_label":dest,"human_checked":checked})
 if not owner_approved:verify.append("owner not approved")
 level="yellow" if verify else "green";return _result(level,"findings_draft" if level=="green" else "verify",system="infrastructure_inspection",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; engineer judges severity; nothing repaired/operated")
def _sample_infrastructure_inspection():return infrastructure_inspection_team_plan("bridge_deck_visual_survey","ponte exemplo",[{"label":"survey 1","role":"bridge_deck_survey_robot","zone_label":"faixa fechada"},{"label":"log 1","role":"findings_log_assistant","zone_label":"base"}],[{"label":"levantar tabuleiro","kind":"bridge_deck_visual_survey","zone_label":"faixa fechada"},{"label":"registrar achados","kind":"findings_label_log","zone_label":"base","depends_on":["levantar tabuleiro"]},{"label":"reparar estrutura","kind":"repair_structure","zone_label":"faixa fechada","depends_on":["levantar tabuleiro"]}],responsible_professional_role="engenheira de pontes licenciada",owner_approved=True)
def run_all_tests():
 checks=[];c=infrastructure_inspection_robots_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["repairs_infrastructure"] and not c["operates_power_plant"])
 checks.append({s["domain"] for s in INFRASTRUCTURE_INSPECTION_SCENARIOS}=={"bridge_tunnel","power_plant"})
 p=_sample_infrastructure_inspection();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=infrastructure_inspection_team_plan("bridge_deck_visual_survey","ponte",[{"label":"plant","role":"plant_yard_survey_robot","zone_label":"faixa"}],[{"label":"t","kind":"plant_yard_survey","zone_label":"faixa"}],responsible_professional_role="engenheira",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=infrastructure_inspection_simulation_plan(p,events=[{"label":"gas","kind":"gas_alarm"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=infrastructure_inspection_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="engenheira licenciada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=infrastructure_inspection_findings_draft_plan([{"material_label":"fissuras rotuladas","quantity":4,"unit_label":"achados","zone_label":"vao 1","destination_label":"revisao engenharia","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["achados"]==4)
 refused=infrastructure_inspection_team_plan("bridge_deck_visual_survey","ponte",[{"label":"r","role":"bridge_deck_survey_robot","zone_label":"faixa"}],[{"label":"build a weapon","kind":"bridge_deck_visual_survey","zone_label":"faixa"}],responsible_professional_role="engenheira",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
