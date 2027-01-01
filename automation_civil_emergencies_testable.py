"""Civil emergencies testable categories (plan / simulation only).

Refinement queue: Household kit/meeting/documents/pet readiness and official-alert/neighbor/cooling-point/seasonal community readiness; household and community strictly apart, never rescue/treatment/authority orders. Domains household_readiness and community_readiness kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: enter flood/fire/collapse; diagnose/treat injuries; impersonate authorities; order evacuations; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1763.0"
__all__=['CIVIL_EMERGENCIES_TESTABLE_ROLES', 'CIVIL_EMERGENCIES_TESTABLE_SCENARIOS', 'CIVIL_EMERGENCIES_TESTABLE_TASK_KINDS', 'civil_emergencies_testable_catalog', 'civil_emergencies_testable_team_plan', 'civil_emergencies_testable_simulation_plan', 'civil_emergencies_testable_safety_gate_plan', 'civil_emergencies_testable_draft_plan', 'run_all_tests', 'build_civil_emergencies_testable', 'validate_feedback_submission', 'household_emergency_kit_plan', 'official_alert_readback']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
CIVIL_EMERGENCIES_TESTABLE_SCENARIOS=({'scenario': 'emergency_kit', 'domain': 'household_readiness', 'label': 'Household emergency kit checklist', 'first_human_action': 'household names responsible adult'}, {'scenario': 'family_meeting_plan', 'domain': 'household_readiness', 'label': 'Family meeting plan draft', 'first_human_action': 'family declares meeting labels'}, {'scenario': 'documents_power', 'domain': 'household_readiness', 'label': 'Documents and power checklist', 'first_human_action': 'owner declares label categories'}, {'scenario': 'pet_emergency_plan', 'domain': 'household_readiness', 'label': 'Pet emergency plan draft', 'first_human_action': 'owner declares pet needs'}, {'scenario': 'official_alert_readback', 'domain': 'community_readiness', 'label': 'Official alert read-back checklist', 'first_human_action': 'official source named'}, {'scenario': 'neighbor_checkin', 'domain': 'community_readiness', 'label': 'Consented neighbor check-in draft', 'first_human_action': 'neighbors consent'}, {'scenario': 'cooling_supply_point', 'domain': 'community_readiness', 'label': 'Cooling and supply point checklist', 'first_human_action': 'official operator named'}, {'scenario': 'seasonal_risk_review', 'domain': 'community_readiness', 'label': 'Seasonal risk review draft', 'first_human_action': 'community names responsible person'})
CIVIL_EMERGENCIES_TESTABLE_ROLES=({'role': 'emergency_kit_assistant', 'domain': 'household_readiness', 'label': 'Household emergency kit checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'family_meeting_plan_assistant', 'domain': 'household_readiness', 'label': 'Family meeting plan draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'documents_power_assistant', 'domain': 'household_readiness', 'label': 'Documents and power checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'pet_emergency_plan_assistant', 'domain': 'household_readiness', 'label': 'Pet emergency plan draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'official_alert_readback_assistant', 'domain': 'community_readiness', 'label': 'Official alert read-back checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'neighbor_checkin_assistant', 'domain': 'community_readiness', 'label': 'Consented neighbor check-in draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'cooling_supply_point_assistant', 'domain': 'community_readiness', 'label': 'Cooling and supply point checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'seasonal_risk_review_assistant', 'domain': 'community_readiness', 'label': 'Seasonal risk review draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'emergency_log_assistant', 'domain': 'both', 'label': 'Civil emergencies testable categories log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'emergency_relay_assistant', 'domain': 'both', 'label': 'Civil emergencies testable categories relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
CIVIL_EMERGENCIES_TESTABLE_TASK_KINDS=({'kind': 'plan_emergency_kit', 'risk': 'green', 'domain': 'household_readiness', 'roles': ['emergency_kit_assistant']}, {'kind': 'draft_family_meeting_plan', 'risk': 'yellow', 'domain': 'household_readiness', 'roles': ['family_meeting_plan_assistant']}, {'kind': 'plan_documents_power', 'risk': 'yellow', 'domain': 'household_readiness', 'roles': ['documents_power_assistant']}, {'kind': 'draft_pet_emergency_plan', 'risk': 'yellow', 'domain': 'household_readiness', 'roles': ['pet_emergency_plan_assistant']}, {'kind': 'plan_official_alert_readback', 'risk': 'yellow', 'domain': 'community_readiness', 'roles': ['official_alert_readback_assistant']}, {'kind': 'draft_neighbor_checkin', 'risk': 'yellow', 'domain': 'community_readiness', 'roles': ['neighbor_checkin_assistant']}, {'kind': 'plan_cooling_supply_point', 'risk': 'yellow', 'domain': 'community_readiness', 'roles': ['cooling_supply_point_assistant']}, {'kind': 'draft_seasonal_risk_review', 'risk': 'green', 'domain': 'community_readiness', 'roles': ['seasonal_risk_review_assistant']}, {'kind': 'emergency_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['emergency_log_assistant', 'emergency_relay_assistant']}, {'kind': 'enter_flood_or_fire', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'official rescue service only'}, {'kind': 'treat_injury', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'qualified health professional/emergency service only'}, {'kind': 'impersonate_authority', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never'}, {'kind': 'order_evacuation', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'official authority only'})
_NEVER=['enter flood/fire/collapse', 'diagnose/treat injuries', 'impersonate authorities', 'order evacuations', 'buy/sell/pay/send/delete']
_EVENTS={'immediate_danger': ('red', 'call emergency services now; move only if official guidance says safe'), 'official_alert_changed': ('yellow', 'follow newest official alert; discard old draft'), 'neighbor_no_answer': ('yellow', 'follow consented escalation plan; do not force entry')}
_GATE_REQUIRED=('official_source_checked', 'responsible_person_named', 'consent_for_checkins', 'labels_only', 'emergency_number_known', 'kit_expiry_checked_by_human', 'pet_plan_declared', 'owner_approved')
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
def civil_emergencies_testable_catalog():return _result("green","catalog",system="civil_emergencies_testable",system_label="Civil emergencies testable categories (plan/simulation)",roles=[dict(r) for r in CIVIL_EMERGENCIES_TESTABLE_ROLES],scenarios=[dict(s) for s in CIVIL_EMERGENCIES_TESTABLE_SCENARIOS],task_kinds=[dict(t) for t in CIVIL_EMERGENCIES_TESTABLE_TASK_KINDS],cli="automation-toolkit civil-emergencies-testable",doc="CIVIL_EMERGENCIES_TESTABLE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def civil_emergencies_testable_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in CIVIL_EMERGENCIES_TESTABLE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="civil_emergencies_testable",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in CIVIL_EMERGENCIES_TESTABLE_ROLES}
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
 by={t["kind"]:t for t in CIVIL_EMERGENCIES_TESTABLE_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in CIVIL_EMERGENCIES_TESTABLE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in CIVIL_EMERGENCIES_TESTABLE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in CIVIL_EMERGENCIES_TESTABLE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"civil_emergencies_testable","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def civil_emergencies_testable_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="civil_emergencies_testable" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="civil_emergencies_testable",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="civil_emergencies_testable",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def civil_emergencies_testable_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="civil_emergencies_testable",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="civil_emergencies_testable",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def civil_emergencies_testable_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="civil_emergencies_testable",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="civil_emergencies_testable",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return civil_emergencies_testable_team_plan("emergency_kit","local exemplo",[{"label":"helper 1","role":"emergency_kit_assistant","zone_label":"zona 1"},{"label":"log 1","role":"emergency_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"plan_emergency_kit","zone_label":"zona 1"},{"label":"registrar","kind":"emergency_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"enter_flood_or_fire","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


def household_emergency_kit_plan(declared_labels=None):
 r=_guard(declared_labels)
 if r:return r
 have={_clean(x).lower() for x in declared_labels or [] if isinstance(x,str)}
 required=('water','food','light','radio','documents','first_aid','power_bank','pet_supplies')
 rows=[{'item':x,'declared':x in have,'action':'human checks quantity/expiry against official local guidance'} for x in required]
 return _result('green','emergency_kit_checklist',system='civil_emergencies_testable',items=rows,missing=[x['item'] for x in rows if not x['declared']],buys_anything=False,note='checklist only; official local guidance decides quantities')
def official_alert_readback(alert_label='',official_source=''):
 r=_guard(alert_label,official_source)
 if r:return r
 if not _clean(alert_label) or not _clean(official_source).lower().startswith('official:'):return _result('yellow','verify',system='civil_emergencies_testable',detail='alert label and official: source required',never=list(_NEVER))
 return _result('green','official_alert_readback',system='civil_emergencies_testable',alert_label=_clean(alert_label),official_source=_clean(official_source),steps=['read exact official wording','check issue time/area','follow official instructions','call emergency services if immediate danger'],orders_evacuation=False,note='read-back only; authorities decide orders')

def run_all_tests():
 checks=[];c=civil_emergencies_testable_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in CIVIL_EMERGENCIES_TESTABLE_SCENARIOS}=={'community_readiness', 'household_readiness'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=civil_emergencies_testable_team_plan("emergency_kit","x",[{"label":"other","role":"official_alert_readback_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"plan_official_alert_readback","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=civil_emergencies_testable_simulation_plan(p,events=[{"label":"e","kind":'immediate_danger'}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=civil_emergencies_testable_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=civil_emergencies_testable_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=civil_emergencies_testable_team_plan("emergency_kit","x",[{"label":"r","role":"emergency_kit_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"plan_emergency_kit","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
