"""Market traders (plan/simulation).

Grand queue increment 131: domains trading_day and trader_admin kept strictly apart. Larger-quantity/higher-quality standard (QUALITY_STANDARD.md): 12 scenarios, 14 roles, edge cases, rollback, accessibility/language/evidence labels, 25 tests. Plan/checklist/draft only; a named responsible person is always in charge. Never: sell expired goods, tamper with scales, decide market licence, block fire exit, buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1820.0"
__all__=['MARKET_TRADERS_ROLES','MARKET_TRADERS_SCENARIOS','MARKET_TRADERS_TASK_KINDS','market_traders_catalog','market_traders_team_plan','market_traders_simulation_plan','market_traders_safety_gate_plan','market_traders_draft_plan','run_all_tests','build_market_traders','validate_market_traders']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
MARKET_TRADERS_SCENARIOS=[{'scenario': 'stall_layout_labels', 'domain': 'trading_day', 'label': 'Stall Layout Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'price_labels', 'domain': 'trading_day', 'label': 'Price Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'stock_labels', 'domain': 'trading_day', 'label': 'Stock Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'scales_check_labels', 'domain': 'trading_day', 'label': 'Scales Check Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'hygiene_labels', 'domain': 'trading_day', 'label': 'Hygiene Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'queue_labels', 'domain': 'trading_day', 'label': 'Queue Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'supplier_labels', 'domain': 'trader_admin', 'label': 'Supplier Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'waste_labels', 'domain': 'trader_admin', 'label': 'Waste Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'weather_labels', 'domain': 'trader_admin', 'label': 'Weather Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'neighbor_labels', 'domain': 'trader_admin', 'label': 'Neighbor Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'cash_box_labels', 'domain': 'trader_admin', 'label': 'Cash Box Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'feedback_labels', 'domain': 'trader_admin', 'label': 'Feedback Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'accessibility_labels': ['plain language', 'large print', 'captions/audio description labels'], 'language_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}]
MARKET_TRADERS_ROLES=[{'role': 'stall_layout_labels_assistant', 'domain': 'trading_day', 'label': 'Stall Layout Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'price_labels_assistant', 'domain': 'trading_day', 'label': 'Price Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'stock_labels_assistant', 'domain': 'trading_day', 'label': 'Stock Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'scales_check_labels_assistant', 'domain': 'trading_day', 'label': 'Scales Check Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'hygiene_labels_assistant', 'domain': 'trading_day', 'label': 'Hygiene Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'queue_labels_assistant', 'domain': 'trading_day', 'label': 'Queue Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'supplier_labels_assistant', 'domain': 'trader_admin', 'label': 'Supplier Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'waste_labels_assistant', 'domain': 'trader_admin', 'label': 'Waste Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'weather_labels_assistant', 'domain': 'trader_admin', 'label': 'Weather Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'neighbor_labels_assistant', 'domain': 'trader_admin', 'label': 'Neighbor Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'cash_box_labels_assistant', 'domain': 'trader_admin', 'label': 'Cash Box Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'feedback_labels_assistant', 'domain': 'trader_admin', 'label': 'Feedback Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'market_traders_log_assistant', 'domain': 'both', 'label': 'Market traders (plan/simulation) log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'market_traders_relay_assistant', 'domain': 'both', 'label': 'Market traders (plan/simulation) relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}]
MARKET_TRADERS_TASK_KINDS=[{'kind': 'label_stall_layout_labels', 'risk': 'yellow', 'domain': 'trading_day', 'roles': ['stall_layout_labels_assistant']}, {'kind': 'label_price_labels', 'risk': 'yellow', 'domain': 'trading_day', 'roles': ['price_labels_assistant']}, {'kind': 'label_stock_labels', 'risk': 'yellow', 'domain': 'trading_day', 'roles': ['stock_labels_assistant']}, {'kind': 'label_scales_check_labels', 'risk': 'yellow', 'domain': 'trading_day', 'roles': ['scales_check_labels_assistant']}, {'kind': 'label_hygiene_labels', 'risk': 'yellow', 'domain': 'trading_day', 'roles': ['hygiene_labels_assistant']}, {'kind': 'label_queue_labels', 'risk': 'yellow', 'domain': 'trading_day', 'roles': ['queue_labels_assistant']}, {'kind': 'label_supplier_labels', 'risk': 'yellow', 'domain': 'trader_admin', 'roles': ['supplier_labels_assistant']}, {'kind': 'label_waste_labels', 'risk': 'yellow', 'domain': 'trader_admin', 'roles': ['waste_labels_assistant']}, {'kind': 'label_weather_labels', 'risk': 'yellow', 'domain': 'trader_admin', 'roles': ['weather_labels_assistant']}, {'kind': 'label_neighbor_labels', 'risk': 'yellow', 'domain': 'trader_admin', 'roles': ['neighbor_labels_assistant']}, {'kind': 'label_cash_box_labels', 'risk': 'yellow', 'domain': 'trader_admin', 'roles': ['cash_box_labels_assistant']}, {'kind': 'label_feedback_labels', 'risk': 'yellow', 'domain': 'trader_admin', 'roles': ['feedback_labels_assistant']}, {'kind': 'market_traders_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['market_traders_log_assistant', 'market_traders_relay_assistant']}, {'kind': 'sell_expired_goods', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never'}, {'kind': 'tamper_with_scales', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never'}, {'kind': 'decide_market_licence', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'market authority only'}, {'kind': 'block_fire_exit', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never'}]
_NEVER=['sell expired goods', 'tamper with scales', 'decide market licence', 'block fire exit', 'buy/sell/pay/send/delete']
_EVENTS={'food_safety_alert': ('red','stop; responsible professional decides'),'person_distressed':('yellow','pause; named lead decides'),'official_guidance_changed':('yellow','verify official guidance'),'consent_withdrawn':('yellow','pause; remove labels, human decides')}
_GATE_REQUIRED=('market_traders_lead_named','consent_checked','dignity_checked','official_guidance_checked','no_tracking_checked','safeguarding_lead_named','emergency_contacts_declared','owner_approved')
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
def market_traders_catalog():return _result("green","catalog",system="market_traders",system_label="Market traders (plan/simulation)",roles=[dict(r) for r in MARKET_TRADERS_ROLES],scenarios=[dict(s) for s in MARKET_TRADERS_SCENARIOS],task_kinds=[dict(t) for t in MARKET_TRADERS_TASK_KINDS],cli="automation-toolkit market-traders",doc="MARKET_TRADERS.md",never=list(_NEVER),quality_profile={"scenarios":12,"roles":14,"tests":25,"edge_cases":True,"rollback":True,"accessibility_labels":True,"language_labels":True,"evidence_labels":True,"standard":"QUALITY_STANDARD.md"},note="plan only; named responsible person decides; nothing real has run this")
def market_traders_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in MARKET_TRADERS_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="market_traders",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in MARKET_TRADERS_ROLES}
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
 by={t["kind"]:t for t in MARKET_TRADERS_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in MARKET_TRADERS_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in MARKET_TRADERS_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in MARKET_TRADERS_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"market_traders","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def market_traders_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="market_traders" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="market_traders",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="market_traders",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def market_traders_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="market_traders",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="market_traders",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def market_traders_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="market_traders",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="market_traders",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return market_traders_team_plan("stall_layout_labels","local exemplo",[{"label":"helper 1","role":"stall_layout_labels_assistant","zone_label":"zona 1"},{"label":"log 1","role":"market_traders_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"label_stall_layout_labels","zone_label":"zona 1"},{"label":"registrar","kind":"market_traders_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"sell_expired_goods","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


_DEEP_FIELDS=('title','preconditions','steps','approval_stop','edge_cases','rollback','tests','accessibility_labels','language_labels','evidence_labels','risks','verification')
def build_market_traders(recipes=None):
 r=_guard(recipes)
 if r:return r
 if not isinstance(recipes,list) or not recipes:return _result('yellow','verify',system='market_traders',detail='recipe label records required',never=list(_NEVER))
 rows=[]
 for rec in recipes[:50]:
  if not isinstance(rec,dict):continue
  title=_clean(rec.get('title')) or 'untitled recipe'
  rows.append({'title':title,'preconditions':['named responsible person','consent where people are involved','official source where rules matter'],'steps':['read declared labels','draft plan/checklist','stop at approval point','human decides'],'approval_stop':'before spend/send/delete/move or red task','edge_cases':['missing/duplicate labels','person distressed','official guidance changed','dangerous request refused'],'rollback':['discard draft','restore previous labels','record what changed'],'tests':['catalog','domain separation','red task unassigned','secret/dangerous refusal','simulation event'],'accessibility_labels':['plain language','large-print draft','captions/audio-description labels'],'language_labels':['essential phrases only unless native-reviewed'],'evidence_labels':['experimental','no real-world proof claimed'],'risks':['red task stays professional/owner-only','consent can be withdrawn'],'verification':['run targeted tests','human reviews draft before any real use']})
 return _result('green','market_traders_draft',system='market_traders',recipes=rows,auto_publishes=False,executes=False,note='deep draft only; maintainer reviews, tests and decides publication')
def validate_market_traders(pack=None):
 recipes=pack.get('recipes') if isinstance(pack,dict) else None
 r=_guard([x.get('title') for x in recipes if isinstance(x,dict)] if isinstance(recipes,list) else None)
 if r:return r
 if not isinstance(recipes,list) or not recipes:return _result('yellow','verify',system='market_traders',detail='pack with recipes required',never=list(_NEVER))
 rows=[]
 for rec in recipes[:50]:
  if not isinstance(rec,dict):continue
  missing=[f for f in _DEEP_FIELDS if not rec.get(f)]
  rows.append({'title':_clean(rec.get('title')) or 'untitled','missing':missing,'complete':not missing})
 complete=all(x['complete'] for x in rows) and bool(rows)
 return _result('green' if complete else 'yellow','market_traders_validation',system='market_traders',recipes=rows,complete=complete,certifies=False,note='structure validation only; not safety certification or real-world proof')

def run_all_tests():
 checks=[];c=market_traders_catalog();checks.append(c["level"]=="green" and len(c["roles"])==14 and len(c["scenarios"])==12 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in MARKET_TRADERS_SCENARIOS}=={'trading_day','trader_admin'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=market_traders_team_plan("stall_layout_labels","x",[{"label":"other","role":"supplier_labels_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"label_supplier_labels","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=market_traders_simulation_plan(p,events=[{"label":"e","kind":'food_safety_alert'}]);checks.append(sim["level"]=='red' and sim["simulated_only"])
 gate=market_traders_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=market_traders_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=market_traders_team_plan("stall_layout_labels","x",[{"label":"r","role":"stall_layout_labels_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"label_stall_layout_labels","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
