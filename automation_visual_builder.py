"""Visual builder (drag blocks) (plan / simulation only).

Owner queue increment 59: Drag-block flow drafts are graph-validated (allowlisted blocks, approval stop required, cycles refused) and rendered as standalone offline HTML; nothing executes. Domains canvas and validation kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: execute visual flows; publish flows; send/pay/delete actions; bypass approval stop; embed secrets; run custom code; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1748.0"
__all__=["VISUAL_BUILDER_ROLES","VISUAL_BUILDER_SCENARIOS","VISUAL_BUILDER_TASK_KINDS","visual_builder_catalog","visual_builder_team_plan","visual_builder_simulation_plan","visual_builder_safety_gate_plan","visual_builder_draft_plan","run_all_tests","validate_visual_flow","render_visual_builder_html"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
VISUAL_BUILDER_SCENARIOS=({'scenario': 'block_palette', 'domain': 'canvas', 'label': 'Block palette labels', 'first_human_action': 'owner chooses block labels'}, {'scenario': 'flow_draft', 'domain': 'canvas', 'label': 'Flow draft blocks', 'first_human_action': 'owner arranges draft blocks'}, {'scenario': 'accessibility_labels', 'domain': 'canvas', 'label': 'Accessibility labels review', 'first_human_action': 'owner checks labels'}, {'scenario': 'template_draft', 'domain': 'canvas', 'label': 'Template draft labels', 'first_human_action': 'owner approves template labels'}, {'scenario': 'graph_validation', 'domain': 'validation', 'label': 'Graph validation', 'first_human_action': 'reviewer checks validation result'}, {'scenario': 'simulation_preview', 'domain': 'validation', 'label': 'Simulation preview', 'first_human_action': 'owner approves preview'}, {'scenario': 'export_json_draft', 'domain': 'validation', 'label': 'Export JSON draft', 'first_human_action': 'owner reviews exported draft'}, {'scenario': 'undo_history_labels', 'domain': 'validation', 'label': 'Undo history labels', 'first_human_action': 'owner reviews history labels'})
VISUAL_BUILDER_ROLES=({'role': 'palette_assistant', 'domain': 'canvas', 'label': 'Palette assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'flow_draft_assistant', 'domain': 'canvas', 'label': 'Flow draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'accessibility_label_assistant', 'domain': 'canvas', 'label': 'Accessibility label assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'template_assistant', 'domain': 'canvas', 'label': 'Template assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'graph_validation_assistant', 'domain': 'validation', 'label': 'Graph validation assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'simulation_preview_assistant', 'domain': 'validation', 'label': 'Simulation preview assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'export_draft_assistant', 'domain': 'validation', 'label': 'Export draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'undo_history_assistant', 'domain': 'validation', 'label': 'Undo history assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'builder_log_assistant', 'domain': 'both', 'label': 'Builder log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'builder_relay_assistant', 'domain': 'both', 'label': 'Builder relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
VISUAL_BUILDER_TASK_KINDS=({'kind': 'draft_block_palette', 'risk': 'green', 'domain': 'canvas', 'roles': ['palette_assistant']}, {'kind': 'draft_visual_flow', 'risk': 'green', 'domain': 'canvas', 'roles': ['flow_draft_assistant']}, {'kind': 'review_accessibility_labels', 'risk': 'yellow', 'domain': 'canvas', 'roles': ['accessibility_label_assistant']}, {'kind': 'draft_template_labels', 'risk': 'green', 'domain': 'canvas', 'roles': ['template_assistant']}, {'kind': 'validate_flow_graph', 'risk': 'yellow', 'domain': 'validation', 'roles': ['graph_validation_assistant']}, {'kind': 'preview_flow_simulation', 'risk': 'green', 'domain': 'validation', 'roles': ['simulation_preview_assistant']}, {'kind': 'draft_export_json', 'risk': 'yellow', 'domain': 'validation', 'roles': ['export_draft_assistant']}, {'kind': 'log_undo_history', 'risk': 'green', 'domain': 'validation', 'roles': ['undo_history_assistant']}, {'kind': 'builder_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['builder_log_assistant', 'builder_relay_assistant']}, {'kind': 'execute_visual_flow', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never execute from builder draft'}, {'kind': 'publish_flow', 'risk': 'red', 'domain': 'canvas', 'roles': [], 'professional': 'owner publishing process only'}, {'kind': 'send_pay_delete_action', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'separate owner switches, off by default'}, {'kind': 'bypass_approval_stop', 'risk': 'red', 'domain': 'validation', 'roles': [], 'professional': 'never bypass approval stop'}, {'kind': 'embed_secret', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never embed secrets'}, {'kind': 'run_custom_code', 'risk': 'red', 'domain': 'validation', 'roles': [], 'professional': 'never run custom code in builder'})
_NEVER=['execute visual flows', 'publish flows', 'send/pay/delete actions', 'bypass approval stop', 'embed secrets', 'run custom code', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'flow_cycle_detected': ('yellow', 'owner fixes cycle before preview'), 'missing_approval_stop': ('yellow', 'add approval stop block'), 'unknown_block_kind': ('yellow', 'use allowlisted blocks only'), 'sensitive_label_found': ('red', 'remove secret; never echo it'), 'accessibility_label_missing': ('yellow', 'add plain-language label')}
_GATE_REQUIRED=('owner_named_and_approved', 'approval_stop_required', 'allowlisted_blocks_only', 'sensitive_labels_absent', 'accessibility_labels_checked', 'simulation_before_any_use', 'export_reviewed_by_owner', 'privacy_review', 'offline_builder', 'local_law_checked')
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
def visual_builder_catalog():return _result("green","catalog",system="visual_builder",system_label="Visual builder (drag blocks) (plan/simulation)",roles=[dict(r) for r in VISUAL_BUILDER_ROLES],scenarios=[dict(s) for s in VISUAL_BUILDER_SCENARIOS],task_kinds=[dict(t) for t in VISUAL_BUILDER_TASK_KINDS],cli="automation-toolkit visual-builder",doc="VISUAL_BUILDER.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def visual_builder_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in VISUAL_BUILDER_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="visual_builder",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in VISUAL_BUILDER_ROLES}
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
 by={t["kind"]:t for t in VISUAL_BUILDER_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in VISUAL_BUILDER_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in VISUAL_BUILDER_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in VISUAL_BUILDER_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"visual_builder","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def visual_builder_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="visual_builder" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="visual_builder",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="visual_builder",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def visual_builder_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="visual_builder",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="visual_builder",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def visual_builder_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="visual_builder",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="visual_builder",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return visual_builder_team_plan("block_palette","local exemplo",[{"label":"helper 1","role":"palette_assistant","zone_label":"zona 1"},{"label":"log 1","role":"builder_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_block_palette","zone_label":"zona 1"},{"label":"registrar","kind":"builder_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"execute_visual_flow","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

_VISUAL_BLOCKS={'start','checklist','decision_green_yellow_red','approval_stop','draft','alert_label','simulation','end'}
def validate_visual_flow(blocks,edges):
 """Validate a drag-block flow graph; never executes it."""
 r=_guard(blocks,edges)
 if r:return r
 if not isinstance(blocks,list) or not blocks or not isinstance(edges,list):return _result('yellow','verify',system='visual_builder',detail='blocks and edges required',never=list(_NEVER))
 ids=set();rows=[];verify=[]
 for b in blocks:
  if not isinstance(b,dict):verify.append('block not record');continue
  bid,kind,label=_clean(b.get('id')),_clean(b.get('kind')),_clean(b.get('label'))
  if not bid or bid in ids:verify.append('duplicate/empty block id')
  ids.add(bid)
  if kind not in _VISUAL_BLOCKS:verify.append(f'{bid or "?"} unknown block kind {kind}')
  if kind in ('draft','alert_label','simulation') and b.get('requires_approval') is not True:verify.append(f'{bid}: action-like block must require approval')
  rows.append({'id':bid,'kind':kind,'label':label,'x':_num(b.get('x')) or 0,'y':_num(b.get('y')) or 0,'requires_approval':b.get('requires_approval') is True})
 kinds={r['kind'] for r in rows}
 if 'start' not in kinds or 'end' not in kinds:verify.append('start and end blocks required')
 if 'approval_stop' not in kinds:verify.append('approval stop block required')
 adj={i:[] for i in ids};indeg={i:0 for i in ids}
 for e in edges:
  if not isinstance(e,dict):verify.append('edge not record');continue
  a,b=_clean(e.get('from')),_clean(e.get('to'))
  if a not in ids or b not in ids:verify.append('edge references unknown block');continue
  adj[a].append(b);indeg[b]+=1
 # cycle check
 stack=[i for i,d in indeg.items() if d==0];seen=0;tmp=dict(indeg)
 while stack:
  n=stack.pop();seen+=1
  for m in adj[n]:
   tmp[m]-=1
   if tmp[m]==0:stack.append(m)
 if seen!=len(ids):verify.append('flow cycle refused')
 level='yellow' if verify else 'green'
 return _result(level,'visual_flow_valid' if level=='green' else 'verify',system='visual_builder',blocks=rows,edges=edges,verify=verify,executes=False,note='validated draft only; nothing was executed, sent, paid or deleted')
def render_visual_builder_html(flow=None):
 """Return standalone offline HTML for the drag-block builder preview."""
 import html as _html
 flow=flow or {'blocks':[{'id':'start','kind':'start','label':'Start / Começar'},{'id':'check','kind':'checklist','label':'Checklist'},{'id':'stop','kind':'approval_stop','label':'Approval stop / Ponto de aprovação'},{'id':'end','kind':'end','label':'End / Fim'}],'edges':[{'from':'start','to':'check'},{'from':'check','to':'stop'},{'from':'stop','to':'end'}]}
 checked=validate_visual_flow(flow.get('blocks'),flow.get('edges'))
 cards=''.join(f'<button class="block" draggable="true" data-id="{_html.escape(b["id"])}">{_html.escape(b["label"] or b["kind"])}<small>{_html.escape(b["kind"])}</small></button>' for b in checked.get('blocks',[]))
 return '<!doctype html><html lang="en"><meta charset="utf-8"><title>Visual builder — plan only</title><style>body{font-family:system-ui;margin:2rem}.block{display:block;margin:.5rem;padding:1rem;border:2px solid #333;border-radius:12px;background:#fff}.block small{display:block}</style><h1>Visual builder / Construtor visual</h1><p>Drag blocks to preview a plan. Nothing executes, sends, pays or deletes. Approval stop is required.</p><main>'+cards+'</main><script>document.querySelectorAll(".block").forEach(b=>b.addEventListener("click",()=>b.classList.toggle("picked")))</script></html>'

def run_all_tests():
 checks=[];c=visual_builder_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in VISUAL_BUILDER_SCENARIOS}=={"canvas","validation"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=visual_builder_team_plan("block_palette","x",[{"label":"other","role":"graph_validation_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"validate_flow_graph","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=visual_builder_simulation_plan(p,events=[{"label":"e","kind":"sensitive_label_found"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=visual_builder_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=visual_builder_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=visual_builder_team_plan("block_palette","x",[{"label":"r","role":"palette_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_block_palette","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 _flow={"blocks":[{"id":"s","kind":"start","label":"Start"},{"id":"a","kind":"approval_stop","label":"Approval"},{"id":"e","kind":"end","label":"End"}],"edges":[{"from":"s","to":"a"},{"from":"a","to":"e"}]};checks.append(validate_visual_flow(_flow["blocks"],_flow["edges"])["level"]=="green" and "Visual builder" in render_visual_builder_html(_flow))
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
