"""OPC UA / Modbus shadow adapters (plan / simulation only).

Owner queue increment 57: Read-only shadow only: declared OPC UA labels and Modbus read frames are checked offline; writes, network connection, interlock bypass, setpoints and machine operation are red/refused. Domains opcua_shadow and modbus_shadow kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: write OPC UA nodes; write Modbus registers/coils; connect industrial networks; bypass interlocks; operate industrial machines; change setpoints; use/store credentials; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1746.0"
__all__=["INDUSTRIAL_SHADOW_ROLES","INDUSTRIAL_SHADOW_SCENARIOS","INDUSTRIAL_SHADOW_TASK_KINDS","industrial_shadow_catalog","industrial_shadow_team_plan","industrial_shadow_simulation_plan","industrial_shadow_safety_gate_plan","industrial_shadow_draft_plan","run_all_tests","parse_modbus_read_frame","opcua_node_snapshot"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
INDUSTRIAL_SHADOW_SCENARIOS=({'scenario': 'opcua_tag_inventory', 'domain': 'opcua_shadow', 'label': 'OPC UA tag inventory labels', 'first_human_action': 'engineer declares node labels'}, {'scenario': 'opcua_quality_log', 'domain': 'opcua_shadow', 'label': 'OPC UA quality log', 'first_human_action': 'engineer declares quality labels'}, {'scenario': 'opcua_alarm_history_labels', 'domain': 'opcua_shadow', 'label': 'OPC UA alarm history labels', 'first_human_action': 'operator declares alarm labels'}, {'scenario': 'opcua_subscription_simulation', 'domain': 'opcua_shadow', 'label': 'OPC UA subscription simulation', 'first_human_action': 'engineer approves simulation'}, {'scenario': 'modbus_register_map', 'domain': 'modbus_shadow', 'label': 'Modbus register map labels', 'first_human_action': 'engineer declares register labels'}, {'scenario': 'modbus_read_frame_check', 'domain': 'modbus_shadow', 'label': 'Modbus read frame check', 'first_human_action': 'engineer supplies declared frame'}, {'scenario': 'modbus_exception_log', 'domain': 'modbus_shadow', 'label': 'Modbus exception log labels', 'first_human_action': 'operator declares exception labels'}, {'scenario': 'modbus_polling_simulation', 'domain': 'modbus_shadow', 'label': 'Modbus polling simulation', 'first_human_action': 'engineer approves simulation'})
INDUSTRIAL_SHADOW_ROLES=({'role': 'opcua_inventory_assistant', 'domain': 'opcua_shadow', 'label': 'OPC UA inventory assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'opcua_quality_assistant', 'domain': 'opcua_shadow', 'label': 'OPC UA quality assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'opcua_alarm_assistant', 'domain': 'opcua_shadow', 'label': 'OPC UA alarm assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'opcua_simulation_assistant', 'domain': 'opcua_shadow', 'label': 'OPC UA simulation assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'modbus_map_assistant', 'domain': 'modbus_shadow', 'label': 'Modbus map assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'modbus_frame_assistant', 'domain': 'modbus_shadow', 'label': 'Modbus frame assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'modbus_exception_assistant', 'domain': 'modbus_shadow', 'label': 'Modbus exception assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'modbus_simulation_assistant', 'domain': 'modbus_shadow', 'label': 'Modbus simulation assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'industrial_log_assistant', 'domain': 'both', 'label': 'Industrial log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'industrial_relay_assistant', 'domain': 'both', 'label': 'Industrial relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
INDUSTRIAL_SHADOW_TASK_KINDS=({'kind': 'inventory_opcua_tags', 'risk': 'green', 'domain': 'opcua_shadow', 'roles': ['opcua_inventory_assistant']}, {'kind': 'log_opcua_quality', 'risk': 'yellow', 'domain': 'opcua_shadow', 'roles': ['opcua_quality_assistant']}, {'kind': 'log_opcua_alarms', 'risk': 'yellow', 'domain': 'opcua_shadow', 'roles': ['opcua_alarm_assistant']}, {'kind': 'simulate_opcua_subscription', 'risk': 'green', 'domain': 'opcua_shadow', 'roles': ['opcua_simulation_assistant']}, {'kind': 'map_modbus_registers', 'risk': 'green', 'domain': 'modbus_shadow', 'roles': ['modbus_map_assistant']}, {'kind': 'check_modbus_read_frame', 'risk': 'yellow', 'domain': 'modbus_shadow', 'roles': ['modbus_frame_assistant']}, {'kind': 'log_modbus_exceptions', 'risk': 'yellow', 'domain': 'modbus_shadow', 'roles': ['modbus_exception_assistant']}, {'kind': 'simulate_modbus_polling', 'risk': 'green', 'domain': 'modbus_shadow', 'roles': ['modbus_simulation_assistant']}, {'kind': 'industrial_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['industrial_log_assistant', 'industrial_relay_assistant']}, {'kind': 'write_opcua_node', 'risk': 'red', 'domain': 'opcua_shadow', 'roles': [], 'professional': 'never in shadow; plant engineer/manufacturer layer'}, {'kind': 'write_modbus_register_coil', 'risk': 'red', 'domain': 'modbus_shadow', 'roles': [], 'professional': 'never in shadow; plant engineer/manufacturer layer'}, {'kind': 'connect_industrial_network', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'authorized plant network team only'}, {'kind': 'bypass_interlock', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never bypass safety interlocks'}, {'kind': 'operate_industrial_machine', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'licensed operator/manufacturer certified layer'}, {'kind': 'change_setpoint', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'named plant engineer'}, {'kind': 'use_industrial_credentials', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never share/store credentials here'})
_NEVER=['write OPC UA nodes', 'write Modbus registers/coils', 'connect industrial networks', 'bypass interlocks', 'operate industrial machines', 'change setpoints', 'use/store credentials', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'safety_interlock_alarm': ('red', 'stop simulation; plant operator/engineer now'), 'bad_quality_spike': ('yellow', 'engineer verifies declared labels'), 'crc_mismatch': ('yellow', 'frame not trusted; engineer checks source'), 'unknown_write_request': ('red', 'refuse write; shadow is read-only'), 'network_unavailable': ('yellow', 'stay offline; no connection attempted')}
_GATE_REQUIRED=('engineer_named_and_approved', 'read_only_shadow_confirmed', 'no_endpoint_or_credentials', 'manufacturer_layer_owns_motion', 'interlocks_never_bypassed', 'official_protocol_sources', 'plant_safety_review', 'privacy_review', 'offline_simulation_only', 'local_law_checked')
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
def industrial_shadow_catalog():return _result("green","catalog",system="industrial_shadow",system_label="OPC UA / Modbus shadow adapters (plan/simulation)",roles=[dict(r) for r in INDUSTRIAL_SHADOW_ROLES],scenarios=[dict(s) for s in INDUSTRIAL_SHADOW_SCENARIOS],task_kinds=[dict(t) for t in INDUSTRIAL_SHADOW_TASK_KINDS],cli="automation-toolkit industrial-shadow",doc="INDUSTRIAL_SHADOW.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def industrial_shadow_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in INDUSTRIAL_SHADOW_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="industrial_shadow",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in INDUSTRIAL_SHADOW_ROLES}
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
 by={t["kind"]:t for t in INDUSTRIAL_SHADOW_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in INDUSTRIAL_SHADOW_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in INDUSTRIAL_SHADOW_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in INDUSTRIAL_SHADOW_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"industrial_shadow","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def industrial_shadow_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="industrial_shadow" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="industrial_shadow",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="industrial_shadow",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def industrial_shadow_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="industrial_shadow",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="industrial_shadow",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def industrial_shadow_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="industrial_shadow",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="industrial_shadow",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return industrial_shadow_team_plan("opcua_tag_inventory","local exemplo",[{"label":"helper 1","role":"opcua_inventory_assistant","zone_label":"zona 1"},{"label":"log 1","role":"industrial_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"inventory_opcua_tags","zone_label":"zona 1"},{"label":"registrar","kind":"industrial_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"write_opcua_node","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

def _modbus_crc16(data):
 crc=0xFFFF
 for b in data:
  crc^=b
  for _ in range(8):
   crc=(crc>>1)^0xA001 if crc&1 else crc>>1
 return crc
def parse_modbus_read_frame(frame):
 """Validate a declared Modbus RTU read response; never opens a bus."""
 if isinstance(frame,str):
  try:frame=bytes.fromhex(frame.replace(' ',''))
  except ValueError:return _result('yellow','verify',system='industrial_shadow',detail='hex frame required',never=list(_NEVER))
 if not isinstance(frame,(bytes,bytearray)) or len(frame)<5:return _result('yellow','verify',system='industrial_shadow',detail='frame too short',never=list(_NEVER))
 frame=bytes(frame);function=frame[1]
 if function not in (3,4):return _result('red','refused_write_or_unknown_function',system='industrial_shadow',function=function,detail='only read holding/input register responses (3/4) are parsed; writes are refused',never=list(_NEVER))
 expected=_modbus_crc16(frame[:-2]);actual=frame[-2]|(frame[-1]<<8)
 if expected!=actual:return _result('yellow','verify_crc',system='industrial_shadow',detail='CRC mismatch; frame not trusted',never=list(_NEVER))
 byte_count=frame[2]
 if byte_count%2 or len(frame)!=3+byte_count+2:return _result('yellow','verify_length',system='industrial_shadow',detail='byte count does not match frame',never=list(_NEVER))
 registers=[int.from_bytes(frame[3+i:5+i],'big') for i in range(0,byte_count,2)]
 return _result('green','modbus_read_frame_parsed',system='industrial_shadow',unit_id=frame[0],function=function,registers=registers,read_only=True,note='declared frame only; no bus, socket or machine was contacted')
def opcua_node_snapshot(nodes):
 """Validate declared OPC UA node labels/quality; no endpoint is contacted."""
 r=_guard(nodes)
 if r:return r
 if not isinstance(nodes,list) or not nodes:return _result('yellow','verify',system='industrial_shadow',detail='node labels required',never=list(_NEVER))
 rows=[];verify=[]
 for n in nodes:
  if not isinstance(n,dict):verify.append('node not record');continue
  label,quality=_clean(n.get('node_label')),_clean(n.get('quality'))
  if not label:verify.append('node label required')
  if quality not in ('good','uncertain','bad'):verify.append(f'{label or "?"} quality must be good/uncertain/bad')
  if n.get('writable') is True:verify.append(f'{label}: writable node refused in shadow mode')
  if any(k in n for k in ('endpoint','username','password','certificate')):verify.append(f'{label}: endpoint/credential fields refused')
  rows.append({'node_label':label,'quality':quality,'value_label':_clean(n.get('value_label')),'read_only':True})
 level='yellow' if verify else 'green'
 return _result(level,'opcua_shadow_snapshot' if level=='green' else 'verify',system='industrial_shadow',nodes=rows,verify=verify,read_only=True,note='declared labels only; no OPC UA server was contacted')

def run_all_tests():
 checks=[];c=industrial_shadow_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in INDUSTRIAL_SHADOW_SCENARIOS}=={"opcua_shadow","modbus_shadow"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=industrial_shadow_team_plan("opcua_tag_inventory","x",[{"label":"other","role":"modbus_map_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"map_modbus_registers","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=industrial_shadow_simulation_plan(p,events=[{"label":"e","kind":"safety_interlock_alarm"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=industrial_shadow_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=industrial_shadow_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=industrial_shadow_team_plan("opcua_tag_inventory","x",[{"label":"r","role":"opcua_inventory_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"inventory_opcua_tags","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 checks.append(parse_modbus_read_frame(bytes([1,3,2,0,42])+_modbus_crc16(bytes([1,3,2,0,42])).to_bytes(2,"little"))["registers"]==[42]);checks.append(parse_modbus_read_frame(bytes([1,6,0,1,0,1,0,0]))["level"]=="red");checks.append(opcua_node_snapshot([{"node_label":"temperature label","quality":"good","value_label":"declared"}])["level"]=="green")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
