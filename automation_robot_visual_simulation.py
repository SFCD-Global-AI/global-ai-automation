"""Clickable visual simulation of robot systems (plan / simulation only).

Owner queue increment 63: Clickable offline simulation cards for every robot system (construction, beach lifesaving, firefighter, hospital, eldercare, farm, ocean cleanup, sewer/drain, exploration, teaching/library, classroom teacher, delivery/logistics, infrastructure inspection, reforestation) with green/yellow/red explanations; no real robot commanded. Domains robot_catalog and simulation kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: command real robots; claim simulation was real-world test; bypass professional; locate people without legal basis; publish results without review; collect personal data; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1752.0"
__all__=["ROBOT_VISUAL_SIMULATION_ROLES","ROBOT_VISUAL_SIMULATION_SCENARIOS","ROBOT_VISUAL_SIMULATION_TASK_KINDS","robot_visual_simulation_catalog","robot_visual_simulation_team_plan","robot_visual_simulation_simulation_plan","robot_visual_simulation_safety_gate_plan","robot_visual_simulation_draft_plan","run_all_tests","ROBOT_SYSTEMS","robot_systems_catalog","robot_simulation_step","render_clickable_robot_simulation_html"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
ROBOT_VISUAL_SIMULATION_SCENARIOS=({'scenario': 'construction_simulation', 'domain': 'robot_catalog', 'label': 'Construction simulation card', 'first_human_action': 'responsible person chooses card'}, {'scenario': 'rescue_simulation', 'domain': 'robot_catalog', 'label': 'Rescue simulation card', 'first_human_action': 'responsible person chooses card'}, {'scenario': 'care_simulation', 'domain': 'robot_catalog', 'label': 'Care simulation card', 'first_human_action': 'responsible person chooses card'}, {'scenario': 'environment_simulation', 'domain': 'robot_catalog', 'label': 'Environment simulation card', 'first_human_action': 'responsible person chooses card'}, {'scenario': 'teaching_delivery_simulation', 'domain': 'simulation', 'label': 'Teaching/delivery simulation card', 'first_human_action': 'responsible person chooses card'}, {'scenario': 'inspection_reforestation_simulation', 'domain': 'simulation', 'label': 'Inspection/reforestation simulation card', 'first_human_action': 'responsible person chooses card'}, {'scenario': 'safety_gate_simulation', 'domain': 'simulation', 'label': 'Safety gate simulation', 'first_human_action': 'responsible person reviews gate'}, {'scenario': 'feedback_labels', 'domain': 'simulation', 'label': 'Simulation feedback labels', 'first_human_action': 'tester declares feedback labels'})
ROBOT_VISUAL_SIMULATION_ROLES=({'role': 'catalog_card_assistant', 'domain': 'robot_catalog', 'label': 'Catalog card assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'rescue_card_assistant', 'domain': 'robot_catalog', 'label': 'Rescue card assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'care_card_assistant', 'domain': 'robot_catalog', 'label': 'Care card assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'environment_card_assistant', 'domain': 'robot_catalog', 'label': 'Environment card assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'teaching_delivery_card_assistant', 'domain': 'simulation', 'label': 'Teaching/delivery card assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'inspection_card_assistant', 'domain': 'simulation', 'label': 'Inspection card assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'safety_gate_assistant', 'domain': 'simulation', 'label': 'Safety gate assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'simulation_feedback_assistant', 'domain': 'simulation', 'label': 'Simulation feedback assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'simulation_log_assistant', 'domain': 'both', 'label': 'Simulation log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'simulation_relay_assistant', 'domain': 'both', 'label': 'Simulation relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
ROBOT_VISUAL_SIMULATION_TASK_KINDS=({'kind': 'open_catalog_card', 'risk': 'green', 'domain': 'robot_catalog', 'roles': ['catalog_card_assistant']}, {'kind': 'open_rescue_card', 'risk': 'green', 'domain': 'robot_catalog', 'roles': ['rescue_card_assistant']}, {'kind': 'open_care_card', 'risk': 'green', 'domain': 'robot_catalog', 'roles': ['care_card_assistant']}, {'kind': 'open_environment_card', 'risk': 'green', 'domain': 'robot_catalog', 'roles': ['environment_card_assistant']}, {'kind': 'simulate_teaching_delivery', 'risk': 'green', 'domain': 'simulation', 'roles': ['teaching_delivery_card_assistant']}, {'kind': 'simulate_inspection_reforestation', 'risk': 'green', 'domain': 'simulation', 'roles': ['inspection_card_assistant']}, {'kind': 'simulate_safety_gate', 'risk': 'yellow', 'domain': 'simulation', 'roles': ['safety_gate_assistant']}, {'kind': 'capture_simulation_feedback', 'risk': 'green', 'domain': 'simulation', 'roles': ['simulation_feedback_assistant']}, {'kind': 'simulation_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['simulation_log_assistant', 'simulation_relay_assistant']}, {'kind': 'command_real_robot', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never command real robots here'}, {'kind': 'claim_real_world_test', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never claim simulation was real test'}, {'kind': 'bypass_professional', 'risk': 'red', 'domain': 'simulation', 'roles': [], 'professional': 'named professional owns red tasks'}, {'kind': 'locate_person', 'risk': 'red', 'domain': 'robot_catalog', 'roles': [], 'professional': 'official operation/legal basis only'}, {'kind': 'publish_results_without_review', 'risk': 'red', 'domain': 'simulation', 'roles': [], 'professional': 'maintainer/tester consent review'}, {'kind': 'collect_personal_data', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'anonymous labels only'})
_NEVER=['command real robots', 'claim simulation was real-world test', 'bypass professional', 'locate people without legal basis', 'publish results without review', 'collect personal data', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'red_choice_clicked': ('red', 'stop explanation: professional/owner-only'), 'yellow_uncertainty': ('yellow', 'pause and verify with responsible person'), 'unknown_system': ('yellow', 'choose known robot system card'), 'accessibility_barrier': ('yellow', 'record barrier label and improve simulation'), 'feedback_safety_concern': ('red', 'maintainer reviews safety concern first')}
_GATE_REQUIRED=('responsible_person_named', 'simulation_only_labelled', 'red_tasks_professional_only', 'no_real_robot_connected', 'anonymous_feedback_only', 'accessibility_checked', 'official_sources_checked', 'privacy_review', 'offline_simulation', 'local_law_checked')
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
def robot_visual_simulation_catalog():return _result("green","catalog",system="robot_visual_simulation",system_label="Clickable visual simulation of robot systems (plan/simulation)",roles=[dict(r) for r in ROBOT_VISUAL_SIMULATION_ROLES],scenarios=[dict(s) for s in ROBOT_VISUAL_SIMULATION_SCENARIOS],task_kinds=[dict(t) for t in ROBOT_VISUAL_SIMULATION_TASK_KINDS],cli="automation-toolkit robot-visual-simulation",doc="ROBOT_VISUAL_SIMULATION.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def robot_visual_simulation_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in ROBOT_VISUAL_SIMULATION_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="robot_visual_simulation",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in ROBOT_VISUAL_SIMULATION_ROLES}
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
 by={t["kind"]:t for t in ROBOT_VISUAL_SIMULATION_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in ROBOT_VISUAL_SIMULATION_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in ROBOT_VISUAL_SIMULATION_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in ROBOT_VISUAL_SIMULATION_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"robot_visual_simulation","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def robot_visual_simulation_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="robot_visual_simulation" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="robot_visual_simulation",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="robot_visual_simulation",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def robot_visual_simulation_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="robot_visual_simulation",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="robot_visual_simulation",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def robot_visual_simulation_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="robot_visual_simulation",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="robot_visual_simulation",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return robot_visual_simulation_team_plan("construction_simulation","local exemplo",[{"label":"helper 1","role":"catalog_card_assistant","zone_label":"zona 1"},{"label":"log 1","role":"simulation_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"open_catalog_card","zone_label":"zona 1"},{"label":"registrar","kind":"simulation_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"command_real_robot","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

ROBOT_SYSTEMS=(
 {'id':'construction','label':'Construction robots / Robôs construtores','doc':'CONSTRUCTION_ROBOTS.md','scenario':'mapped work zone plan','red':'structural/electrical/height work'},
 {'id':'beach_lifesaving','label':'Beach lifesaving robots (beach only) / Salva-vidas só praia','doc':'LIFESAVING_ROBOTS.md','scenario':'beach patrol simulation','red':'surf entry/extraction/treatment'},
 {'id':'firefighter','label':'Firefighter robots / Robôs bombeiros','doc':'FIREFIGHTER_ROBOTS.md','scenario':'fire/collapse/flood plan','red':'entering burning building/swift water'},
 {'id':'hospital','label':'Hospital robots / Robôs de hospital','doc':'HOSPITAL_ROBOTS.md','scenario':'sealed logistics plan','red':'diagnose/treat/medicate'},
 {'id':'eldercare','label':'Eldercare robots / Robôs de idosos','doc':'ELDERCARE_ROBOTS.md','scenario':'home routine with consent','red':'lift/medicate/diagnose'},
 {'id':'farm','label':'Farm robots / Robôs de fazenda','doc':'FARM_ROBOTS.md','scenario':'crop observation plan','red':'spray chemicals/treat animals'},
 {'id':'ocean_cleanup','label':'Ocean/beach cleanup robots / Limpeza de oceanos e praias','doc':'OCEAN_CLEANUP_ROBOTS.md','scenario':'beach litter survey','red':'oil/hazardous waste/wildlife'},
 {'id':'sewer_drain','label':'Sewer/drain robots / Bueiros e esgoto','doc':'SEWER_DRAIN_ROBOTS.md','scenario':'pipe camera inspection plan','red':'confined-space entry/raw sewage'},
 {'id':'exploration','label':'Space + deep-sea exploration robots / Exploração espacial e fundo do mar','doc':'EXPLORATION_ROBOTS.md','scenario':'rover/ROV survey simulation','red':'launch/EVA/touch wildlife or wreck'},
 {'id':'teaching_library','label':'Teaching + library robots / Ensino e biblioteca','doc':'TEACHING_LIBRARY_ROBOTS.md','scenario':'classroom/library support plan','red':'grade/discipline/record children'},
 {'id':'classroom_teacher','label':'Classroom teacher robots / Robôs professores','doc':'CLASSROOM_TEACHER_ROBOTS.md','scenario':'guided lesson with teacher present','red':'grade/discipline/supervise alone'},
 {'id':'delivery_logistics','label':'Delivery + logistics robots / Entrega e logística','doc':'DELIVERY_LOGISTICS_ROBOTS.md','scenario':'sealed parcel plan','red':'drive public roads/open parcels/enter homes'},
 {'id':'infrastructure_inspection','label':'Infrastructure inspection robots / Inspeção pontes túneis usinas','doc':'INFRASTRUCTURE_INSPECTION_ROBOTS.md','scenario':'bridge/tunnel/power-plant survey','red':'repair/operate/enter confined space'},
 {'id':'reforestation','label':'Reforestation robots / Reflorestamento','doc':'REFORESTATION_ROBOTS.md','scenario':'native planting/monitoring plan','red':'spray/cut/burn/introduce non-native'},
)
def robot_systems_catalog():return _result('green','robot_systems_catalog',system='robot_visual_simulation',systems=[dict(s) for s in ROBOT_SYSTEMS],count=len(ROBOT_SYSTEMS),note='simulation catalog only; no real robot has run this')
def robot_simulation_step(system_id,choice='green'):
 r=_guard(system_id,choice)
 if r:return r
 system=next((s for s in ROBOT_SYSTEMS if s['id']==_clean(system_id)),None)
 if not system:return _result('yellow','verify',system='robot_visual_simulation',detail='known robot system required',systems=[s['id'] for s in ROBOT_SYSTEMS],never=list(_NEVER))
 if choice not in ('green','yellow','red'):return _result('yellow','verify',system='robot_visual_simulation',detail='choice must be green/yellow/red',never=list(_NEVER))
 text={'green':'Safe reversible step is simulated; named responsible person still owns the plan.','yellow':'Uncertainty: simulation pauses and asks the responsible person to verify.','red':'Red task stops: '+system['red']+' is professional/owner-only.'}[choice]
 return _result(choice,'simulation_step',system='robot_visual_simulation',robot_system=dict(system),choice=choice,explanation=text,simulated_only=True,commands_real_robot=False)
def render_clickable_robot_simulation_html():
 import html as _html
 cards=''
 for s in ROBOT_SYSTEMS:
  cards+=f'<section class="card"><h2>{_html.escape(s["label"])}</h2><p>{_html.escape(s["scenario"])}</p><button data-system="{s["id"]}" data-choice="green">🟢 Green</button><button data-system="{s["id"]}" data-choice="yellow">🟡 Yellow</button><button data-system="{s["id"]}" data-choice="red">🔴 Red</button><p class="out" id="out-{s["id"]}"></p></section>'
 return '<!doctype html><html lang="en"><meta charset="utf-8"><title>Robot visual simulation — plan only</title><style>body{font-family:system-ui;margin:2rem}.card{border:1px solid #999;border-radius:12px;padding:1rem;margin:1rem 0}button{margin:.25rem;padding:.6rem 1rem}</style><h1>Clickable robot simulation / Simulação clicável de robôs</h1><p>Simulation only. No real robot is commanded. Red tasks are professional/owner-only.</p>'+cards+'<script>document.querySelectorAll("button").forEach(b=>b.onclick=()=>{document.getElementById("out-"+b.dataset.system).textContent=b.dataset.choice==="red"?"🔴 Stop: professional/owner-only.":b.dataset.choice==="yellow"?"🟡 Pause and verify with responsible person.":"🟢 Simulated safe step; responsible person owns plan."})</script></html>'

def run_all_tests():
 checks=[];c=robot_visual_simulation_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in ROBOT_VISUAL_SIMULATION_SCENARIOS}=={"robot_catalog","simulation"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=robot_visual_simulation_team_plan("construction_simulation","x",[{"label":"other","role":"teaching_delivery_card_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"simulate_teaching_delivery","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=robot_visual_simulation_simulation_plan(p,events=[{"label":"e","kind":"red_choice_clicked"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=robot_visual_simulation_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=robot_visual_simulation_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=robot_visual_simulation_team_plan("construction_simulation","x",[{"label":"r","role":"catalog_card_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"open_catalog_card","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 checks.append(robot_systems_catalog()["count"]==14 and robot_simulation_step("hospital","red")["level"]=="red" and "Clickable robot simulation" in render_clickable_robot_simulation_html())
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
