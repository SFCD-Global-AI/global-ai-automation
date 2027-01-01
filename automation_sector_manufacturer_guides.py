"""Sector test guides and manufacturer connection guide (plan / simulation only).

Refinement queue increment 72: Step-by-step sector test guides (school, farm, shop, hospital logistics, beach) and manufacturer connection guide (certified adapter, shadow pilot first, emergency stop, handover); sector guides and manufacturer guide strictly apart. Domains sector_guides and manufacturer_guide kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: command real robots; skip supervised shadow pilot; certify manufacturers; operate without legal basis/insurance; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1761.0"
__all__=["SECTOR_MANUFACTURER_GUIDES_ROLES","SECTOR_MANUFACTURER_GUIDES_SCENARIOS","SECTOR_MANUFACTURER_GUIDES_TASK_KINDS","sector_manufacturer_guides_catalog","sector_manufacturer_guides_team_plan","sector_manufacturer_guides_simulation_plan","sector_manufacturer_guides_safety_gate_plan","sector_manufacturer_guides_draft_plan","run_all_tests","build_sector_manufacturer_guides","validate_feedback_submission",'build_sector_test_guide','manufacturer_connection_checklist']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
SECTOR_MANUFACTURER_GUIDES_SCENARIOS=({'scenario': 'school_guide', 'domain': 'sector_guides', 'label': 'School test guide draft', 'first_human_action': 'school names responsible teacher'}, {'scenario': 'farm_guide', 'domain': 'sector_guides', 'label': 'Farm test guide draft', 'first_human_action': 'farmer names responsible person'}, {'scenario': 'shop_guide', 'domain': 'sector_guides', 'label': 'Shop test guide draft', 'first_human_action': 'owner names responsible person'}, {'scenario': 'hospital_guide', 'domain': 'sector_guides', 'label': 'Hospital logistics test guide', 'first_human_action': 'hospital names responsible clinician'}, {'scenario': 'beach_guide', 'domain': 'manufacturer_guide', 'label': 'Beach lifesaving test guide', 'first_human_action': 'lifeguard service names lead'}, {'scenario': 'adapter_checklist', 'domain': 'manufacturer_guide', 'label': 'Certified adapter checklist', 'first_human_action': 'manufacturer declares adapter'}, {'scenario': 'shadow_pilot_steps', 'domain': 'manufacturer_guide', 'label': 'Shadow pilot steps draft', 'first_human_action': 'manufacturer + owner approve'}, {'scenario': 'handover_checklist', 'domain': 'manufacturer_guide', 'label': 'Handover checklist draft', 'first_human_action': 'manufacturer + owner sign off'})
SECTOR_MANUFACTURER_GUIDES_ROLES=({'role': 'school_guide_assistant', 'domain': 'sector_guides', 'label': 'School test guide draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'farm_guide_assistant', 'domain': 'sector_guides', 'label': 'Farm test guide draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'shop_guide_assistant', 'domain': 'sector_guides', 'label': 'Shop test guide draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'hospital_guide_assistant', 'domain': 'sector_guides', 'label': 'Hospital logistics test guide assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'beach_guide_assistant', 'domain': 'manufacturer_guide', 'label': 'Beach lifesaving test guide assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'adapter_checklist_assistant', 'domain': 'manufacturer_guide', 'label': 'Certified adapter checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'shadow_pilot_steps_assistant', 'domain': 'manufacturer_guide', 'label': 'Shadow pilot steps draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'handover_checklist_assistant', 'domain': 'manufacturer_guide', 'label': 'Handover checklist draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'sector_log_assistant', 'domain': 'both', 'label': 'Sector log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'sector_relay_assistant', 'domain': 'both', 'label': 'Sector relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
SECTOR_MANUFACTURER_GUIDES_TASK_KINDS=({'kind': 'draft_school_guide', 'risk': 'yellow', 'domain': 'sector_guides', 'roles': ['school_guide_assistant']}, {'kind': 'draft_farm_guide', 'risk': 'green', 'domain': 'sector_guides', 'roles': ['farm_guide_assistant']}, {'kind': 'draft_shop_guide', 'risk': 'green', 'domain': 'sector_guides', 'roles': ['shop_guide_assistant']}, {'kind': 'draft_hospital_guide', 'risk': 'yellow', 'domain': 'sector_guides', 'roles': ['hospital_guide_assistant']}, {'kind': 'draft_beach_guide', 'risk': 'yellow', 'domain': 'manufacturer_guide', 'roles': ['beach_guide_assistant']}, {'kind': 'check_adapter_labels', 'risk': 'yellow', 'domain': 'manufacturer_guide', 'roles': ['adapter_checklist_assistant']}, {'kind': 'draft_shadow_pilot_steps', 'risk': 'yellow', 'domain': 'manufacturer_guide', 'roles': ['shadow_pilot_steps_assistant']}, {'kind': 'draft_handover_checklist', 'risk': 'green', 'domain': 'manufacturer_guide', 'roles': ['handover_checklist_assistant']}, {'kind': 'sector_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['sector_log_assistant', 'sector_relay_assistant']}, {'kind': 'command_real_robot', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'manufacturer certified layer + responsible professional only'}, {'kind': 'skip_shadow_pilot', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never skip supervised shadow pilot'}, {'kind': 'certify_manufacturer', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'only accredited certifier'}, {'kind': 'operate_without_insurance_or_law', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner/manufacturer legal duty'})
_NEVER=['command real robots', 'skip supervised shadow pilot', 'certify manufacturers', 'operate without legal basis/insurance', 'buy/sell/pay/send/delete']
_EVENTS={'pilot_safety_concern': ('red', 'stop pilot; responsible professional reviews'), 'adapter_mismatch': ('red', 'stop; manufacturer fixes certified adapter'), 'tester_confused': ('yellow', 'improve guide; no pressure on tester')}
_GATE_REQUIRED=('responsible_professional_named', 'shadow_pilot_first', 'certified_adapter_declared', 'emergency_stop_tested', 'legal_basis_checked', 'labels_only', 'accessibility_checked', 'insurance_checked', 'privacy_review', 'owner_approved')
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
def sector_manufacturer_guides_catalog():return _result("green","catalog",system="sector_manufacturer_guides",system_label="Sector test guides and manufacturer connection guide (plan/simulation)",roles=[dict(r) for r in SECTOR_MANUFACTURER_GUIDES_ROLES],scenarios=[dict(s) for s in SECTOR_MANUFACTURER_GUIDES_SCENARIOS],task_kinds=[dict(t) for t in SECTOR_MANUFACTURER_GUIDES_TASK_KINDS],cli="automation-toolkit sector-manufacturer-guides",doc="SECTOR_MANUFACTURER_GUIDES.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def sector_manufacturer_guides_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in SECTOR_MANUFACTURER_GUIDES_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="sector_manufacturer_guides",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in SECTOR_MANUFACTURER_GUIDES_ROLES}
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
 by={t["kind"]:t for t in SECTOR_MANUFACTURER_GUIDES_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in SECTOR_MANUFACTURER_GUIDES_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in SECTOR_MANUFACTURER_GUIDES_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in SECTOR_MANUFACTURER_GUIDES_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"sector_manufacturer_guides","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def sector_manufacturer_guides_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="sector_manufacturer_guides" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="sector_manufacturer_guides",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="sector_manufacturer_guides",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def sector_manufacturer_guides_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="sector_manufacturer_guides",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="sector_manufacturer_guides",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def sector_manufacturer_guides_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="sector_manufacturer_guides",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="sector_manufacturer_guides",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return sector_manufacturer_guides_team_plan("school_guide","local exemplo",[{"label":"helper 1","role":"school_guide_assistant","zone_label":"zona 1"},{"label":"log 1","role":"sector_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_school_guide","zone_label":"zona 1"},{"label":"registrar","kind":"sector_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"command_real_robot","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


_SECTORS={'school':'teacher present; no child data','farm':'farmer/ agronomist responsible; no chemicals','shop':'owner responsible; no payment automation','hospital':'clinician responsible; logistics only, never treatment','beach':'lifeguard lead responsible; beach only'}
def build_sector_test_guide(sector='shop'):
 if sector not in _SECTORS:return _result('yellow','verify',system='sector_manufacturer_guides',detail='known sector required',sectors=sorted(_SECTORS),never=list(_NEVER))
 steps=['name responsible professional','read what it does not do','run 10-minute simulation','try approval stop','record anonymous feedback labels','decide: stop, repeat shadow, or supervised pilot']
 return _result('green','sector_test_guide',system='sector_manufacturer_guides',sector=sector,guardrail=_SECTORS[sector],steps=steps,note='guide draft; sector professional decides')
def manufacturer_connection_checklist(adapter_label=''):
 r=_guard(adapter_label)
 if r:return r
 if not _clean(adapter_label):return _result('yellow','verify',system='sector_manufacturer_guides',detail='declared certified adapter label required',never=list(_NEVER))
 steps=['declare certified adapter + model','shadow mode: observe only, no commands','emergency stop anyone can press, tested','green/yellow/red mapping signed by manufacturer','supervised pilot with responsible professional','audit log review + handover sign-off']
 return _result('green','manufacturer_checklist',system='sector_manufacturer_guides',adapter_label=_clean(adapter_label),steps=steps,commands_real_robot=False,note='checklist only; manufacturer certified layer commands any real robot')

def run_all_tests():
 checks=[];c=sector_manufacturer_guides_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in SECTOR_MANUFACTURER_GUIDES_SCENARIOS}=={'sector_guides','manufacturer_guide'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=sector_manufacturer_guides_team_plan("school_guide","x",[{"label":"other","role":"beach_guide_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"draft_beach_guide","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=sector_manufacturer_guides_simulation_plan(p,events=[{"label":"e","kind":"pilot_safety_concern"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=sector_manufacturer_guides_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=sector_manufacturer_guides_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=sector_manufacturer_guides_team_plan("school_guide","x",[{"label":"r","role":"school_guide_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_school_guide","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
