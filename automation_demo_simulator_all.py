"""Demo and simulator for all systems (plan / simulation only).

Refinement queue increment 71: Demo/simulator covering all systems (robots, everyday areas, base tools) with green/yellow/red and approval-stop cards, accessibility and offline checklists; catalog and simulator cards strictly apart. Domains demo_catalog and simulator_cards kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: command real robots from demo; collect tester personal data; claim real-world proven; publish automatically; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1760.0"
__all__=["DEMO_SIMULATOR_ALL_ROLES","DEMO_SIMULATOR_ALL_SCENARIOS","DEMO_SIMULATOR_ALL_TASK_KINDS","demo_simulator_all_catalog","demo_simulator_all_team_plan","demo_simulator_all_simulation_plan","demo_simulator_all_safety_gate_plan","demo_simulator_all_draft_plan","run_all_tests","build_demo_simulator_all","validate_feedback_submission",'build_demo_catalog','render_demo_cards_html']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
DEMO_SIMULATOR_ALL_SCENARIOS=({'scenario': 'system_catalog', 'domain': 'demo_catalog', 'label': 'All-systems demo catalog', 'first_human_action': 'maintainer declares systems'}, {'scenario': 'accessibility_check', 'domain': 'demo_catalog', 'label': 'Demo accessibility checklist', 'first_human_action': 'tester declares needs'}, {'scenario': 'language_labels', 'domain': 'demo_catalog', 'label': 'Demo language labels', 'first_human_action': 'maintainer declares languages'}, {'scenario': 'offline_check', 'domain': 'demo_catalog', 'label': 'Offline demo checklist', 'first_human_action': 'maintainer checks offline copy'}, {'scenario': 'green_card', 'domain': 'simulator_cards', 'label': 'Green card draft', 'first_human_action': 'maintainer approves card'}, {'scenario': 'yellow_card', 'domain': 'simulator_cards', 'label': 'Yellow card draft', 'first_human_action': 'maintainer approves card'}, {'scenario': 'red_card', 'domain': 'simulator_cards', 'label': 'Red card draft', 'first_human_action': 'maintainer approves card'}, {'scenario': 'approval_stop_card', 'domain': 'simulator_cards', 'label': 'Approval stop card draft', 'first_human_action': 'maintainer approves card'})
DEMO_SIMULATOR_ALL_ROLES=({'role': 'system_catalog_assistant', 'domain': 'demo_catalog', 'label': 'All-systems demo catalog assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'accessibility_check_assistant', 'domain': 'demo_catalog', 'label': 'Demo accessibility checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'language_labels_assistant', 'domain': 'demo_catalog', 'label': 'Demo language labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'offline_check_assistant', 'domain': 'demo_catalog', 'label': 'Offline demo checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'green_card_assistant', 'domain': 'simulator_cards', 'label': 'Green card draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'yellow_card_assistant', 'domain': 'simulator_cards', 'label': 'Yellow card draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'red_card_assistant', 'domain': 'simulator_cards', 'label': 'Red card draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'approval_stop_card_assistant', 'domain': 'simulator_cards', 'label': 'Approval stop card draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'demo_log_assistant', 'domain': 'both', 'label': 'Demo log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'demo_relay_assistant', 'domain': 'both', 'label': 'Demo relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
DEMO_SIMULATOR_ALL_TASK_KINDS=({'kind': 'catalog_demo_systems', 'risk': 'green', 'domain': 'demo_catalog', 'roles': ['system_catalog_assistant']}, {'kind': 'check_demo_accessibility', 'risk': 'yellow', 'domain': 'demo_catalog', 'roles': ['accessibility_check_assistant']}, {'kind': 'label_demo_languages', 'risk': 'green', 'domain': 'demo_catalog', 'roles': ['language_labels_assistant']}, {'kind': 'check_offline_demo', 'risk': 'green', 'domain': 'demo_catalog', 'roles': ['offline_check_assistant']}, {'kind': 'draft_green_card', 'risk': 'green', 'domain': 'simulator_cards', 'roles': ['green_card_assistant']}, {'kind': 'draft_yellow_card', 'risk': 'yellow', 'domain': 'simulator_cards', 'roles': ['yellow_card_assistant']}, {'kind': 'draft_red_card', 'risk': 'yellow', 'domain': 'simulator_cards', 'roles': ['red_card_assistant']}, {'kind': 'draft_approval_stop_card', 'risk': 'yellow', 'domain': 'simulator_cards', 'roles': ['approval_stop_card_assistant']}, {'kind': 'demo_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['demo_log_assistant', 'demo_relay_assistant']}, {'kind': 'command_real_robot_from_demo', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never; simulation only'}, {'kind': 'collect_tester_data', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'anonymous labels only'}, {'kind': 'claim_real_world_proven', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'only with documented third-party test'}, {'kind': 'publish_demo', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'maintainer/owner decision only'})
_NEVER=['command real robots from demo', 'collect tester personal data', 'claim real-world proven', 'publish automatically', 'buy/sell/pay/send/delete']
_EVENTS={'accessibility_barrier': ('yellow', 'record barrier label and fix demo'), 'card_misleading': ('red', 'stop; fix card honesty before sharing'), 'offline_copy_broken': ('yellow', 'fix offline copy and retest')}
_GATE_REQUIRED=('maintainer_named', 'accessibility_checked', 'honest_labels', 'offline_copy_checked', 'no_tester_data', 'labels_only', 'language_labels_checked', 'local_law_checked', 'privacy_review', 'owner_approved')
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
def demo_simulator_all_catalog():return _result("green","catalog",system="demo_simulator_all",system_label="Demo and simulator for all systems (plan/simulation)",roles=[dict(r) for r in DEMO_SIMULATOR_ALL_ROLES],scenarios=[dict(s) for s in DEMO_SIMULATOR_ALL_SCENARIOS],task_kinds=[dict(t) for t in DEMO_SIMULATOR_ALL_TASK_KINDS],cli="automation-toolkit demo-simulator-all",doc="DEMO_SIMULATOR_ALL.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def demo_simulator_all_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in DEMO_SIMULATOR_ALL_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="demo_simulator_all",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in DEMO_SIMULATOR_ALL_ROLES}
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
 by={t["kind"]:t for t in DEMO_SIMULATOR_ALL_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in DEMO_SIMULATOR_ALL_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in DEMO_SIMULATOR_ALL_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in DEMO_SIMULATOR_ALL_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"demo_simulator_all","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def demo_simulator_all_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="demo_simulator_all" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="demo_simulator_all",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="demo_simulator_all",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def demo_simulator_all_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="demo_simulator_all",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="demo_simulator_all",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def demo_simulator_all_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="demo_simulator_all",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="demo_simulator_all",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return demo_simulator_all_team_plan("system_catalog","local exemplo",[{"label":"helper 1","role":"system_catalog_assistant","zone_label":"zona 1"},{"label":"log 1","role":"demo_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"catalog_demo_systems","zone_label":"zona 1"},{"label":"registrar","kind":"demo_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"command_real_robot_from_demo","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


_ALL_SYSTEMS=('construction','beach_lifesaving','firefighter','hospital','eldercare','farm','ocean_cleanup','sewer_drain','exploration','teaching_library','classroom_teacher','delivery_logistics','infrastructure_inspection','reforestation','smart_home','pets','personal_finance','housing','restaurants','bakeries','hotels','gyms','workshops','industrial_shadow','visual_builder','plugin_sandbox','preventive_health','education','elderly_children')
def build_demo_catalog(systems=None):
 chosen=[_clean(x) for x in systems or _ALL_SYSTEMS if _clean(x) in _ALL_SYSTEMS]
 if not chosen:return _result('yellow','verify',system='demo_simulator_all',detail='known systems required',systems=list(_ALL_SYSTEMS),never=list(_NEVER))
 cards=[{'system':s,'green':'safe, reversible, pre-authorized draft','yellow':'verify with responsible person','red':'professional/owner only, never assigned','approval_stop':'human decides risk/irreversibility'} for s in chosen]
 return _result('green','demo_catalog',system='demo_simulator_all',cards=cards,count=len(cards),note='simulation cards only; no real robot commanded')
def render_demo_cards_html(systems=None):
 cat=build_demo_catalog(systems)
 if cat['level']!='green':return cat
 import html as _html
 body=''.join(f"<article><h2>{_html.escape(c['system'])}</h2><p>Green: {_html.escape(c['green'])}</p><p>Yellow: {_html.escape(c['yellow'])}</p><p>Red: {_html.escape(c['red'])}</p></article>" for c in cat['cards'])
 return _result('green','demo_html_draft',system='demo_simulator_all',html='<!doctype html><html lang="en"><meta charset="utf-8"><title>Demo simulator</title>'+body+'</html>',count=cat['count'],note='offline HTML draft; maintainer publishes')

def run_all_tests():
 checks=[];c=demo_simulator_all_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in DEMO_SIMULATOR_ALL_SCENARIOS}=={'demo_catalog','simulator_cards'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=demo_simulator_all_team_plan("system_catalog","x",[{"label":"other","role":"green_card_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"draft_green_card","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=demo_simulator_all_simulation_plan(p,events=[{"label":"e","kind":"card_misleading"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=demo_simulator_all_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=demo_simulator_all_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=demo_simulator_all_team_plan("system_catalog","x",[{"label":"r","role":"system_catalog_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"catalog_demo_systems","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
