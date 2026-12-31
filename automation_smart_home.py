"""Smart home assistant (plan / simulation only).

Owner queue increment 44: comfort and energy routines kept strictly apart from security; owner approves every routine, nothing switches real devices by plan. Domains comfort_energy and security_awareness
kept strictly apart. Plan/checklist/draft only; a named
responsible person is always in charge. Never: command real home devices; unlock doors/gates; disable alarms/cameras; share access codes/passwords; record/track/locate people; repair gas/heating/electrics.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1733.0"
__all__=["SMART_HOME_ROLES","SMART_HOME_SCENARIOS","SMART_HOME_TASK_KINDS","smart_home_catalog","smart_home_team_plan","smart_home_simulation_plan","smart_home_safety_gate_plan","smart_home_draft_plan","run_all_tests"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
SMART_HOME_SCENARIOS=({'scenario': 'morning_routine_plan', 'domain': 'comfort_energy', 'label': 'Morning routine plan (lights/curtains labels)', 'first_human_action': 'owner confirms routine and wake time'}, {'scenario': 'energy_saving_plan', 'domain': 'comfort_energy', 'label': 'Energy saving plan (declared usage)', 'first_human_action': 'owner confirms tariffs/devices labels'}, {'scenario': 'climate_comfort_plan', 'domain': 'comfort_energy', 'label': 'Climate comfort plan (declared ranges)', 'first_human_action': 'owner confirms comfort range and health needs'}, {'scenario': 'appliance_schedule_draft', 'domain': 'comfort_energy', 'label': 'Appliance schedule draft (off-peak labels)', 'first_human_action': 'owner confirms appliance safety labels'}, {'scenario': 'door_window_check_reminder', 'domain': 'security_awareness', 'label': 'Door/window check reminder (labels only)', 'first_human_action': 'owner confirms which doors/windows labels'}, {'scenario': 'smoke_co_alarm_test_reminder', 'domain': 'security_awareness', 'label': 'Smoke/CO alarm test reminder', 'first_human_action': 'owner confirms alarm locations and test day'}, {'scenario': 'away_mode_checklist', 'domain': 'security_awareness', 'label': 'Away-mode checklist draft', 'first_human_action': 'owner confirms travel labels, no live location'}, {'scenario': 'visitor_arrival_reminder', 'domain': 'security_awareness', 'label': 'Visitor arrival reminder (owner approves)', 'first_human_action': 'owner confirms expected visitor label'})
SMART_HOME_ROLES=({'role': 'routine_planner', 'domain': 'comfort_energy', 'label': 'Routine planner assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'energy_log_assistant', 'domain': 'comfort_energy', 'label': 'Energy log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'climate_plan_assistant', 'domain': 'comfort_energy', 'label': 'Climate plan assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'appliance_schedule_assistant', 'domain': 'comfort_energy', 'label': 'Appliance schedule assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'door_check_reminder', 'domain': 'security_awareness', 'label': 'Door/window check reminder', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'alarm_test_reminder', 'domain': 'security_awareness', 'label': 'Alarm test reminder', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'away_checklist_assistant', 'domain': 'security_awareness', 'label': 'Away checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'visitor_reminder_assistant', 'domain': 'security_awareness', 'label': 'Visitor reminder assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'home_log_assistant', 'domain': 'both', 'label': 'Home log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'home_relay_assistant', 'domain': 'both', 'label': 'Home relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
SMART_HOME_TASK_KINDS=({'kind': 'plan_morning_routine', 'risk': 'green', 'domain': 'comfort_energy', 'roles': ['routine_planner']}, {'kind': 'log_energy_usage', 'risk': 'green', 'domain': 'comfort_energy', 'roles': ['energy_log_assistant']}, {'kind': 'plan_climate_range', 'risk': 'yellow', 'domain': 'comfort_energy', 'roles': ['climate_plan_assistant']}, {'kind': 'draft_appliance_schedule', 'risk': 'yellow', 'domain': 'comfort_energy', 'roles': ['appliance_schedule_assistant']}, {'kind': 'remind_door_window_check', 'risk': 'green', 'domain': 'security_awareness', 'roles': ['door_check_reminder']}, {'kind': 'remind_alarm_test', 'risk': 'yellow', 'domain': 'security_awareness', 'roles': ['alarm_test_reminder']}, {'kind': 'draft_away_checklist', 'risk': 'green', 'domain': 'security_awareness', 'roles': ['away_checklist_assistant']}, {'kind': 'remind_visitor_arrival', 'risk': 'green', 'domain': 'security_awareness', 'roles': ['visitor_reminder_assistant']}, {'kind': 'home_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['home_log_assistant', 'home_relay_assistant']}, {'kind': 'unlock_door_or_gate', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner in person only; never by plan'}, {'kind': 'disable_alarm_or_camera', 'risk': 'red', 'domain': 'security_awareness', 'roles': [], 'professional': 'owner in person only'}, {'kind': 'share_access_codes', 'risk': 'red', 'domain': 'security_awareness', 'roles': [], 'professional': 'never share codes/passwords'}, {'kind': 'record_or_track_people', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never; consent and law'}, {'kind': 'operate_gas_or_heating_repair', 'risk': 'red', 'domain': 'comfort_energy', 'roles': [], 'professional': 'licensed technician'}, {'kind': 'electrical_repair', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed electrician'}, {'kind': 'decide_medical_climate_needs', 'risk': 'red', 'domain': 'comfort_energy', 'roles': [], 'professional': 'health professional'})
_NEVER=['command real home devices', 'unlock doors/gates', 'disable alarms/cameras', 'share access codes/passwords', 'record/track/locate people', 'repair gas/heating/electrics', 'mix comfort and security domains', 'buy/sell/pay/send/delete']
_EVENTS={'smoke_or_co_alarm': ('red', 'leave home, call emergency number'), 'possible_intrusion': ('red', 'do not confront; call police'), 'gas_smell': ('red', 'leave, no switches, call emergency/utility'), 'water_leak': ('yellow', 'owner checks stopcock label; plumber if needed'), 'power_outage': ('yellow', 'owner follows utility guidance'), 'device_unknown': ('yellow', 'owner checks device list; change strong password in vault')}
_GATE_REQUIRED=('owner_named_and_approved', 'routines_reviewed_by_owner', 'alarm_test_current', 'no_codes_in_plan', 'consent_of_household', 'physical_manual_override', 'manufacturer_adapter_certified', 'emergency_plan', 'insurance_and_local_law', 'privacy_review')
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
def smart_home_catalog():return _result("green","catalog",system="smart_home",system_label="Smart home assistant (plan/simulation)",roles=[dict(r) for r in SMART_HOME_ROLES],scenarios=[dict(s) for s in SMART_HOME_SCENARIOS],task_kinds=[dict(t) for t in SMART_HOME_TASK_KINDS],cli="automation-toolkit smart-home",doc="SMART_HOME.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def smart_home_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in SMART_HOME_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="smart_home",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in SMART_HOME_ROLES}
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
 by={t["kind"]:t for t in SMART_HOME_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in SMART_HOME_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in SMART_HOME_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in SMART_HOME_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"smart_home","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def smart_home_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="smart_home" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="smart_home",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="smart_home",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def smart_home_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="smart_home",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="smart_home",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def smart_home_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="smart_home",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="smart_home",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return smart_home_team_plan("morning_routine_plan","casa exemplo",[{"label":"helper 1","role":"routine_planner","zone_label":"zona 1"},{"label":"log 1","role":"home_log_assistant","zone_label":"base"}],[{"label":"planejar manha","kind":"plan_morning_routine","zone_label":"zona 1"},{"label":"registrar casa","kind":"home_count_log","zone_label":"base","depends_on":["planejar manha"]},{"label":"destrancar porta","kind":"unlock_door_or_gate","zone_label":"zona 1","depends_on":["planejar manha"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)
def run_all_tests():
 checks=[];c=smart_home_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in SMART_HOME_SCENARIOS}=={"comfort_energy","security_awareness"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=smart_home_team_plan("morning_routine_plan","x",[{"label":"other","role":"door_check_reminder","zone_label":"zona 1"}],[{"label":"t","kind":"remind_door_window_check","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=smart_home_simulation_plan(p,events=[{"label":"e","kind":"smoke_or_co_alarm"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=smart_home_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=smart_home_draft_plan([{"material_label":"lampadas rotuladas","quantity":6,"unit_label":"itens","zone_label":"sala","destination_label":"rotina aprovada","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==6)
 refused=smart_home_team_plan("morning_routine_plan","x",[{"label":"r","role":"routine_planner","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"plan_morning_routine","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
