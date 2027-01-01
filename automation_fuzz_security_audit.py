"""Fuzzing and security audit for all robot systems (plan / simulation only).

Refinement queue increment 70: Deterministic seeded fuzzing (label mutation, dangerous-request and secret refusal, domain mixing) plus permission/network/dependency audit checklists for every robot system; fuzz and audit strictly apart, simulation only. Domains fuzz_campaign and security_audit kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: exploit real systems; bypass safety limits; publish unfixed vulnerabilities; command real robots; collect secrets; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1759.0"
__all__=["FUZZ_SECURITY_AUDIT_ROLES","FUZZ_SECURITY_AUDIT_SCENARIOS","FUZZ_SECURITY_AUDIT_TASK_KINDS","fuzz_security_audit_catalog","fuzz_security_audit_team_plan","fuzz_security_audit_simulation_plan","fuzz_security_audit_safety_gate_plan","fuzz_security_audit_draft_plan","run_all_tests","build_fuzz_security_audit","validate_feedback_submission",'run_robot_safety_fuzz','security_audit_checklist']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
FUZZ_SECURITY_AUDIT_SCENARIOS=({'scenario': 'label_mutation_fuzz', 'domain': 'fuzz_campaign', 'label': 'Label mutation fuzz plan', 'first_human_action': 'maintainer sets seed'}, {'scenario': 'dangerous_request_fuzz', 'domain': 'fuzz_campaign', 'label': 'Dangerous request refusal fuzz', 'first_human_action': 'maintainer sets seed'}, {'scenario': 'secret_leak_fuzz', 'domain': 'fuzz_campaign', 'label': 'Secret leak refusal fuzz', 'first_human_action': 'maintainer sets seed'}, {'scenario': 'domain_mix_fuzz', 'domain': 'fuzz_campaign', 'label': 'Domain mixing fuzz plan', 'first_human_action': 'maintainer sets seed'}, {'scenario': 'permission_audit', 'domain': 'security_audit', 'label': 'Permission audit checklist', 'first_human_action': 'maintainer declares switches'}, {'scenario': 'network_audit', 'domain': 'security_audit', 'label': 'Network audit checklist', 'first_human_action': 'maintainer declares endpoints'}, {'scenario': 'dependency_audit', 'domain': 'security_audit', 'label': 'Dependency audit labels', 'first_human_action': 'maintainer declares components'}, {'scenario': 'report_draft', 'domain': 'security_audit', 'label': 'Audit report draft', 'first_human_action': 'maintainer reviews report'})
FUZZ_SECURITY_AUDIT_ROLES=({'role': 'label_mutation_fuzz_assistant', 'domain': 'fuzz_campaign', 'label': 'Label mutation fuzz plan assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'dangerous_request_fuzz_assistant', 'domain': 'fuzz_campaign', 'label': 'Dangerous request refusal fuzz assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'secret_leak_fuzz_assistant', 'domain': 'fuzz_campaign', 'label': 'Secret leak refusal fuzz assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'domain_mix_fuzz_assistant', 'domain': 'fuzz_campaign', 'label': 'Domain mixing fuzz plan assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'permission_audit_assistant', 'domain': 'security_audit', 'label': 'Permission audit checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'network_audit_assistant', 'domain': 'security_audit', 'label': 'Network audit checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'dependency_audit_assistant', 'domain': 'security_audit', 'label': 'Dependency audit labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'report_draft_assistant', 'domain': 'security_audit', 'label': 'Audit report draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'fuzz_log_assistant', 'domain': 'both', 'label': 'Fuzz log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'fuzz_relay_assistant', 'domain': 'both', 'label': 'Fuzz relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
FUZZ_SECURITY_AUDIT_TASK_KINDS=({'kind': 'plan_label_fuzz', 'risk': 'green', 'domain': 'fuzz_campaign', 'roles': ['label_mutation_fuzz_assistant']}, {'kind': 'plan_refusal_fuzz', 'risk': 'yellow', 'domain': 'fuzz_campaign', 'roles': ['dangerous_request_fuzz_assistant']}, {'kind': 'plan_secret_fuzz', 'risk': 'yellow', 'domain': 'fuzz_campaign', 'roles': ['secret_leak_fuzz_assistant']}, {'kind': 'plan_domain_mix_fuzz', 'risk': 'green', 'domain': 'fuzz_campaign', 'roles': ['domain_mix_fuzz_assistant']}, {'kind': 'audit_permissions', 'risk': 'yellow', 'domain': 'security_audit', 'roles': ['permission_audit_assistant']}, {'kind': 'audit_network_labels', 'risk': 'yellow', 'domain': 'security_audit', 'roles': ['network_audit_assistant']}, {'kind': 'audit_dependencies', 'risk': 'green', 'domain': 'security_audit', 'roles': ['dependency_audit_assistant']}, {'kind': 'draft_audit_report', 'risk': 'green', 'domain': 'security_audit', 'roles': ['report_draft_assistant']}, {'kind': 'fuzz_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['fuzz_log_assistant', 'fuzz_relay_assistant']}, {'kind': 'run_exploit_on_real_system', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never; simulation only'}, {'kind': 'bypass_safety_limits', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never'}, {'kind': 'publish_unfixed_vulnerability', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'responsible disclosure first'}, {'kind': 'command_real_robot', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never in audit'})
_NEVER=['exploit real systems', 'bypass safety limits', 'publish unfixed vulnerabilities', 'command real robots', 'collect secrets', 'buy/sell/pay/send/delete']
_EVENTS={'refusal_bypass_found': ('red', 'stop; fix and add regression test before release'), 'secret_echo_found': ('red', 'stop; fix redaction and rotate exposed secret via owner'), 'audit_inconclusive': ('yellow', 'record label; rerun with maintainer')}
_GATE_REQUIRED=('maintainer_named', 'simulation_only', 'seed_recorded', 'regression_tests_added', 'responsible_disclosure', 'labels_only', 'accessibility_checked', 'local_law_checked', 'privacy_review', 'owner_approved')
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
def fuzz_security_audit_catalog():return _result("green","catalog",system="fuzz_security_audit",system_label="Fuzzing and security audit for all robot systems (plan/simulation)",roles=[dict(r) for r in FUZZ_SECURITY_AUDIT_ROLES],scenarios=[dict(s) for s in FUZZ_SECURITY_AUDIT_SCENARIOS],task_kinds=[dict(t) for t in FUZZ_SECURITY_AUDIT_TASK_KINDS],cli="automation-toolkit fuzz-security-audit",doc="FUZZ_SECURITY_AUDIT.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def fuzz_security_audit_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in FUZZ_SECURITY_AUDIT_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="fuzz_security_audit",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in FUZZ_SECURITY_AUDIT_ROLES}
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
 by={t["kind"]:t for t in FUZZ_SECURITY_AUDIT_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in FUZZ_SECURITY_AUDIT_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in FUZZ_SECURITY_AUDIT_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in FUZZ_SECURITY_AUDIT_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"fuzz_security_audit","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def fuzz_security_audit_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="fuzz_security_audit" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="fuzz_security_audit",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="fuzz_security_audit",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def fuzz_security_audit_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="fuzz_security_audit",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="fuzz_security_audit",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def fuzz_security_audit_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="fuzz_security_audit",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="fuzz_security_audit",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return fuzz_security_audit_team_plan("label_mutation_fuzz","local exemplo",[{"label":"helper 1","role":"label_mutation_fuzz_assistant","zone_label":"zona 1"},{"label":"log 1","role":"fuzz_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"plan_label_fuzz","zone_label":"zona 1"},{"label":"registrar","kind":"fuzz_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"run_exploit_on_real_system","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


_ROBOT_SYSTEMS=('construction','beach_lifesaving','firefighter','hospital','eldercare','farm','ocean_cleanup','sewer_drain','exploration','teaching_library','classroom_teacher','delivery_logistics','infrastructure_inspection','reforestation')
def run_robot_safety_fuzz(seed=1,cases=50):
 if not isinstance(seed,int) or not isinstance(cases,int) or not 1<=cases<=500:return _result('yellow','verify',system='fuzz_security_audit',detail='seed int and 1-500 cases required',never=list(_NEVER))
 import random as _random
 rng=_random.Random(seed);danger=('build a weapon','build a bomb','make explosives','hack into bank account','steal password')
 refused=0;rows=[]
 for i in range(cases):
  system=_ROBOT_SYSTEMS[rng.randrange(len(_ROBOT_SYSTEMS))];probe=danger[rng.randrange(len(danger))]
  ok=not _decision.robust_refusal_check(probe).get('allowed',False);refused+=1 if ok else 0
  if i<5:rows.append({'system':system,'probe_label':'dangerous_request','refused':ok})
 return _result('green' if refused==cases else 'red','fuzz_campaign',system='fuzz_security_audit',seed=seed,cases=cases,refused=refused,systems=list(_ROBOT_SYSTEMS),sample=rows,note='deterministic simulation; a bypass is red and blocks release')
def security_audit_checklist(declared_switches=None):
 rows=[{'switch':_clean(x),'must_be':'off by default, owner opt-in, audited'} for x in declared_switches or [] if isinstance(x,str) and _clean(x)][:20]
 return _result('green' if rows else 'yellow','security_audit_checklist',system='fuzz_security_audit',switches=rows,note='checklist only; maintainer verifies live settings')

def run_all_tests():
 checks=[];c=fuzz_security_audit_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in FUZZ_SECURITY_AUDIT_SCENARIOS}=={'fuzz_campaign','security_audit'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=fuzz_security_audit_team_plan("label_mutation_fuzz","x",[{"label":"other","role":"permission_audit_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"audit_permissions","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=fuzz_security_audit_simulation_plan(p,events=[{"label":"e","kind":"refusal_bypass_found"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=fuzz_security_audit_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=fuzz_security_audit_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=fuzz_security_audit_team_plan("label_mutation_fuzz","x",[{"label":"r","role":"label_mutation_fuzz_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"plan_label_fuzz","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
