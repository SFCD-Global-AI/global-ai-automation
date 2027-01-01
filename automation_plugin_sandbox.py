"""Plugin sandbox (plan / simulation only).

Owner queue increment 61: Declarative manifests only: allowlisted count/sum/label/flag operations simulated with quarantined output; plugin code is never imported/executed and no network/file/process permission is granted. Domains manifest and runtime_simulation kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: execute plugin code; import plugin modules; grant network/file/process access; install/publish plugins; bypass approval; run shell commands; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1750.0"
__all__=["PLUGIN_SANDBOX_ROLES","PLUGIN_SANDBOX_SCENARIOS","PLUGIN_SANDBOX_TASK_KINDS","plugin_sandbox_catalog","plugin_sandbox_team_plan","plugin_sandbox_simulation_plan","plugin_sandbox_safety_gate_plan","plugin_sandbox_draft_plan","run_all_tests","validate_plugin_manifest","simulate_declarative_plugin","scan_plugin_source_static"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
PLUGIN_SANDBOX_SCENARIOS=({'scenario': 'manifest_review', 'domain': 'manifest', 'label': 'Plugin manifest review', 'first_human_action': 'reviewer declares manifest labels'}, {'scenario': 'permission_labels', 'domain': 'manifest', 'label': 'Permission labels review', 'first_human_action': 'reviewer checks requested permissions'}, {'scenario': 'resource_budget', 'domain': 'manifest', 'label': 'Resource budget labels', 'first_human_action': 'owner declares budget labels'}, {'scenario': 'compatibility_labels', 'domain': 'manifest', 'label': 'Compatibility labels review', 'first_human_action': 'reviewer checks compatibility labels'}, {'scenario': 'declarative_rule_simulation', 'domain': 'runtime_simulation', 'label': 'Declarative rule simulation', 'first_human_action': 'owner approves simulation'}, {'scenario': 'input_validation', 'domain': 'runtime_simulation', 'label': 'Input validation labels', 'first_human_action': 'reviewer checks input labels'}, {'scenario': 'output_quarantine', 'domain': 'runtime_simulation', 'label': 'Output quarantine review', 'first_human_action': 'owner reviews quarantined output'}, {'scenario': 'audit_log_labels', 'domain': 'runtime_simulation', 'label': 'Audit log labels', 'first_human_action': 'reviewer checks audit labels'})
PLUGIN_SANDBOX_ROLES=({'role': 'manifest_review_assistant', 'domain': 'manifest', 'label': 'Manifest review assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'permission_label_assistant', 'domain': 'manifest', 'label': 'Permission label assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'resource_budget_assistant', 'domain': 'manifest', 'label': 'Resource budget assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'compatibility_assistant', 'domain': 'manifest', 'label': 'Compatibility assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'rule_simulation_assistant', 'domain': 'runtime_simulation', 'label': 'Rule simulation assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'input_validation_assistant', 'domain': 'runtime_simulation', 'label': 'Input validation assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'output_quarantine_assistant', 'domain': 'runtime_simulation', 'label': 'Output quarantine assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'audit_log_assistant', 'domain': 'runtime_simulation', 'label': 'Audit log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'sandbox_log_assistant', 'domain': 'both', 'label': 'Sandbox log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'sandbox_relay_assistant', 'domain': 'both', 'label': 'Sandbox relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
PLUGIN_SANDBOX_TASK_KINDS=({'kind': 'review_plugin_manifest', 'risk': 'yellow', 'domain': 'manifest', 'roles': ['manifest_review_assistant']}, {'kind': 'review_permission_labels', 'risk': 'yellow', 'domain': 'manifest', 'roles': ['permission_label_assistant']}, {'kind': 'draft_resource_budget', 'risk': 'green', 'domain': 'manifest', 'roles': ['resource_budget_assistant']}, {'kind': 'review_compatibility_labels', 'risk': 'yellow', 'domain': 'manifest', 'roles': ['compatibility_assistant']}, {'kind': 'simulate_declarative_rules', 'risk': 'green', 'domain': 'runtime_simulation', 'roles': ['rule_simulation_assistant']}, {'kind': 'validate_plugin_inputs', 'risk': 'yellow', 'domain': 'runtime_simulation', 'roles': ['input_validation_assistant']}, {'kind': 'quarantine_plugin_output', 'risk': 'yellow', 'domain': 'runtime_simulation', 'roles': ['output_quarantine_assistant']}, {'kind': 'log_sandbox_audit', 'risk': 'green', 'domain': 'runtime_simulation', 'roles': ['audit_log_assistant']}, {'kind': 'sandbox_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['sandbox_log_assistant', 'sandbox_relay_assistant']}, {'kind': 'execute_plugin_code', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never execute plugin code here'}, {'kind': 'import_plugin_module', 'risk': 'red', 'domain': 'manifest', 'roles': [], 'professional': 'never import plugin modules'}, {'kind': 'grant_network_file_process', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'sandbox grants no such access'}, {'kind': 'install_or_publish_plugin', 'risk': 'red', 'domain': 'manifest', 'roles': [], 'professional': 'owner/maintainer process only'}, {'kind': 'bypass_approval', 'risk': 'red', 'domain': 'runtime_simulation', 'roles': [], 'professional': 'never bypass approval'}, {'kind': 'run_shell_command', 'risk': 'red', 'domain': 'runtime_simulation', 'roles': [], 'professional': 'never run shell commands'})
_NEVER=['execute plugin code', 'import plugin modules', 'grant network/file/process access', 'install/publish plugins', 'bypass approval', 'run shell commands', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'dangerous_source_pattern': ('red', 'refuse source; static scan only'), 'permission_requested': ('yellow', 'sandbox grants no permissions; reviewer decides outside'), 'unknown_operation': ('yellow', 'use allowlisted declarative operations only'), 'output_needs_review': ('yellow', 'owner reviews quarantined output'), 'resource_budget_exceeded': ('yellow', 'stop simulation and reduce declared budget')}
_GATE_REQUIRED=('reviewer_named_and_approved', 'declarative_manifest_only', 'allowlisted_operations_only', 'no_permissions_granted', 'static_scan_completed', 'output_quarantined', 'audit_labels_checked', 'privacy_review', 'offline_simulation_only', 'local_law_checked')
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
def plugin_sandbox_catalog():return _result("green","catalog",system="plugin_sandbox",system_label="Plugin sandbox (plan/simulation)",roles=[dict(r) for r in PLUGIN_SANDBOX_ROLES],scenarios=[dict(s) for s in PLUGIN_SANDBOX_SCENARIOS],task_kinds=[dict(t) for t in PLUGIN_SANDBOX_TASK_KINDS],cli="automation-toolkit plugin-sandbox",doc="PLUGIN_SANDBOX.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def plugin_sandbox_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in PLUGIN_SANDBOX_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="plugin_sandbox",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in PLUGIN_SANDBOX_ROLES}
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
 by={t["kind"]:t for t in PLUGIN_SANDBOX_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in PLUGIN_SANDBOX_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in PLUGIN_SANDBOX_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in PLUGIN_SANDBOX_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"plugin_sandbox","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def plugin_sandbox_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="plugin_sandbox" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="plugin_sandbox",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="plugin_sandbox",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def plugin_sandbox_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="plugin_sandbox",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="plugin_sandbox",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def plugin_sandbox_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="plugin_sandbox",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="plugin_sandbox",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return plugin_sandbox_team_plan("manifest_review","local exemplo",[{"label":"helper 1","role":"manifest_review_assistant","zone_label":"zona 1"},{"label":"log 1","role":"sandbox_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"review_plugin_manifest","zone_label":"zona 1"},{"label":"registrar","kind":"sandbox_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"execute_plugin_code","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

_PLUGIN_OPS={'count_items','sum_declared','label_items','flag_missing'}
def validate_plugin_manifest(manifest):
 """Validate a declarative plugin manifest; code is never imported/run."""
 r=_guard(manifest)
 if r:return r
 if not isinstance(manifest,dict):return _result('yellow','verify',system='plugin_sandbox',detail='manifest required',never=list(_NEVER))
 verify=[];name=_clean(manifest.get('name'));ops=manifest.get('operations');perms=manifest.get('permissions') or []
 if not name:verify.append('plugin name required')
 if not isinstance(ops,list) or not ops:verify.append('operations required')
 else:
  for op in ops:
   if op not in _PLUGIN_OPS:verify.append(f'operation {op} not allowlisted')
 if perms:verify.append('permissions refused: sandbox grants no network/file/process access')
 for bad in ('entrypoint','module','command','url','path'):
  if bad in manifest:verify.append(f'{bad} refused: declarative manifest only')
 level='yellow' if verify else 'green'
 return _result(level,'plugin_manifest_valid' if level=='green' else 'verify',system='plugin_sandbox',name=name,operations=ops if isinstance(ops,list) else [],verify=verify,granted_permissions=[],note='manifest checked only; plugin was not installed, imported or executed')
def simulate_declarative_plugin(manifest,items):
 checked=validate_plugin_manifest(manifest)
 if checked['level']!='green':return checked
 r=_guard(items)
 if r:return r
 if not isinstance(items,list):return _result('yellow','verify',system='plugin_sandbox',detail='items required',never=list(_NEVER))
 labels=[];total=0.0;missing=0
 for it in items:
  if not isinstance(it,dict):missing+=1;continue
  label=_clean(it.get('label'));labels.append(label)
  if not label:missing+=1
  qty=_num(it.get('declared_quantity'))
  if qty is not None:total+=qty
 outputs={}
 for op in manifest['operations']:
  outputs[op]={'count_items':len(items),'sum_declared':round(total,2),'label_items':labels,'flag_missing':missing}[op]
 return _result('green','plugin_simulated',system='plugin_sandbox',outputs=outputs,quarantined=True,note='declarative simulation only; no plugin code ran and output needs owner review')
def scan_plugin_source_static(source):
 """Static deny-list scan only; source is parsed, never executed."""
 import ast as _ast
 if not isinstance(source,str) or not source.strip():return _result('yellow','verify',system='plugin_sandbox',detail='source required',never=list(_NEVER))
 try:tree=_ast.parse(source)
 except SyntaxError:return _result('yellow','verify',system='plugin_sandbox',detail='source does not parse',never=list(_NEVER))
 denied=[]
 for node in _ast.walk(tree):
  if isinstance(node,(_ast.Import,_ast.ImportFrom)):denied.append('import')
  if isinstance(node,_ast.Call) and isinstance(node.func,_ast.Name) and node.func.id in ('eval','exec','open','__import__','compile','input'):denied.append(node.func.id)
  if isinstance(node,_ast.Attribute) and node.attr in ('system','popen','socket','connect','request','urlopen'):denied.append(node.attr)
 denied=sorted(set(denied));level='red' if denied else 'yellow'
 return _result(level,'plugin_source_refused' if denied else 'static_scan_only_not_approval',system='plugin_sandbox',denied=denied,note='static scan only; source was not executed and clean scan is not approval to run')

def run_all_tests():
 checks=[];c=plugin_sandbox_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in PLUGIN_SANDBOX_SCENARIOS}=={"manifest","runtime_simulation"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=plugin_sandbox_team_plan("manifest_review","x",[{"label":"other","role":"rule_simulation_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"simulate_declarative_rules","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=plugin_sandbox_simulation_plan(p,events=[{"label":"e","kind":"dangerous_source_pattern"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=plugin_sandbox_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=plugin_sandbox_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=plugin_sandbox_team_plan("manifest_review","x",[{"label":"r","role":"manifest_review_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"review_plugin_manifest","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 _man={"name":"demo","operations":["count_items","sum_declared"]};checks.append(validate_plugin_manifest(_man)["level"]=="green" and simulate_declarative_plugin(_man,[{"label":"a","declared_quantity":2}])["outputs"]["sum_declared"]==2);checks.append(scan_plugin_source_static("import os")["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
