"""Signable conformance report + SBOM (plan / simulation only).

Owner queue increment 58: Canonical report can be HMAC-signed/verified with a transient key (integrity only, certifies nothing); CycloneDX-like SBOM is built from declared components/hashes. Domains report and sbom kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: certify compliance; sign for another person; publish releases; claim compliance; hide vulnerabilities; use/store private keys; alter evidence; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1747.0"
__all__=["CONFORMANCE_SBOM_ROLES","CONFORMANCE_SBOM_SCENARIOS","CONFORMANCE_SBOM_TASK_KINDS","conformance_sbom_catalog","conformance_sbom_team_plan","conformance_sbom_simulation_plan","conformance_sbom_safety_gate_plan","conformance_sbom_draft_plan","run_all_tests","canonical_conformance_report","sign_conformance_report_hmac","verify_conformance_report_hmac","build_sbom"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
CONFORMANCE_SBOM_SCENARIOS=({'scenario': 'evidence_checklist', 'domain': 'report', 'label': 'Conformance evidence checklist', 'first_human_action': 'reviewer declares evidence labels'}, {'scenario': 'signer_review', 'domain': 'report', 'label': 'Signer review checklist', 'first_human_action': 'named signer reviews report'}, {'scenario': 'exception_log', 'domain': 'report', 'label': 'Exception log labels', 'first_human_action': 'reviewer declares exceptions'}, {'scenario': 'release_verification', 'domain': 'report', 'label': 'Release verification checklist', 'first_human_action': 'maintainer declares release labels'}, {'scenario': 'component_inventory', 'domain': 'sbom', 'label': 'Component inventory labels', 'first_human_action': 'maintainer declares components'}, {'scenario': 'license_labels_review', 'domain': 'sbom', 'label': 'License labels review', 'first_human_action': 'reviewer checks license labels'}, {'scenario': 'hash_manifest', 'domain': 'sbom', 'label': 'Hash manifest labels', 'first_human_action': 'maintainer declares hashes'}, {'scenario': 'vulnerability_label_review', 'domain': 'sbom', 'label': 'Vulnerability label review', 'first_human_action': 'security reviewer declares labels'})
CONFORMANCE_SBOM_ROLES=({'role': 'evidence_assistant', 'domain': 'report', 'label': 'Evidence assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'signer_review_assistant', 'domain': 'report', 'label': 'Signer review assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'exception_log_assistant', 'domain': 'report', 'label': 'Exception log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'release_verify_assistant', 'domain': 'report', 'label': 'Release verification assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'component_inventory_assistant', 'domain': 'sbom', 'label': 'Component inventory assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'license_review_assistant', 'domain': 'sbom', 'label': 'License review assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'hash_manifest_assistant', 'domain': 'sbom', 'label': 'Hash manifest assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'vulnerability_label_assistant', 'domain': 'sbom', 'label': 'Vulnerability label assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'conformance_log_assistant', 'domain': 'both', 'label': 'Conformance log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'conformance_relay_assistant', 'domain': 'both', 'label': 'Conformance relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
CONFORMANCE_SBOM_TASK_KINDS=({'kind': 'draft_evidence_checklist', 'risk': 'green', 'domain': 'report', 'roles': ['evidence_assistant']}, {'kind': 'review_signer_checklist', 'risk': 'yellow', 'domain': 'report', 'roles': ['signer_review_assistant']}, {'kind': 'log_exceptions', 'risk': 'yellow', 'domain': 'report', 'roles': ['exception_log_assistant']}, {'kind': 'verify_release_labels', 'risk': 'yellow', 'domain': 'report', 'roles': ['release_verify_assistant']}, {'kind': 'inventory_components', 'risk': 'green', 'domain': 'sbom', 'roles': ['component_inventory_assistant']}, {'kind': 'review_license_labels', 'risk': 'yellow', 'domain': 'sbom', 'roles': ['license_review_assistant']}, {'kind': 'draft_hash_manifest', 'risk': 'yellow', 'domain': 'sbom', 'roles': ['hash_manifest_assistant']}, {'kind': 'review_vulnerability_labels', 'risk': 'yellow', 'domain': 'sbom', 'roles': ['vulnerability_label_assistant']}, {'kind': 'conformance_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['conformance_log_assistant', 'conformance_relay_assistant']}, {'kind': 'certify_compliance', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never certify here; accredited body only'}, {'kind': 'sign_for_another', 'risk': 'red', 'domain': 'report', 'roles': [], 'professional': 'named signer only'}, {'kind': 'publish_release', 'risk': 'red', 'domain': 'report', 'roles': [], 'professional': 'maintainer release process only'}, {'kind': 'claim_compliance', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never claim compliance from draft'}, {'kind': 'hide_vulnerability', 'risk': 'red', 'domain': 'sbom', 'roles': [], 'professional': 'never hide; security reviewer decides'}, {'kind': 'use_private_key', 'risk': 'red', 'domain': 'report', 'roles': [], 'professional': 'never store/use private keys here'}, {'kind': 'alter_evidence', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never alter evidence'})
_NEVER=['certify compliance', 'sign for another person', 'publish releases', 'claim compliance', 'hide vulnerabilities', 'use/store private keys', 'alter evidence', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'signature_mismatch': ('red', 'stop; report not trusted until signer reviews'), 'unknown_component_hash': ('yellow', 'maintainer verifies declared hash'), 'critical_vulnerability_label': ('yellow', 'security reviewer decides disclosure/fix'), 'missing_evidence': ('yellow', 'reviewer completes evidence labels'), 'license_conflict_label': ('yellow', 'legal/reviewer checks license labels')}
_GATE_REQUIRED=('reviewer_named_and_approved', 'signer_named', 'evidence_labels_complete', 'sbom_components_declared', 'hashes_verified_by_maintainer', 'vulnerabilities_not_hidden', 'signing_keys_not_stored', 'official_standards_sources', 'privacy_review', 'local_law_checked')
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
def conformance_sbom_catalog():return _result("green","catalog",system="conformance_sbom",system_label="Signable conformance report + SBOM (plan/simulation)",roles=[dict(r) for r in CONFORMANCE_SBOM_ROLES],scenarios=[dict(s) for s in CONFORMANCE_SBOM_SCENARIOS],task_kinds=[dict(t) for t in CONFORMANCE_SBOM_TASK_KINDS],cli="automation-toolkit conformance-sbom",doc="CONFORMANCE_SBOM.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def conformance_sbom_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in CONFORMANCE_SBOM_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="conformance_sbom",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in CONFORMANCE_SBOM_ROLES}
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
 by={t["kind"]:t for t in CONFORMANCE_SBOM_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in CONFORMANCE_SBOM_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in CONFORMANCE_SBOM_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in CONFORMANCE_SBOM_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"conformance_sbom","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def conformance_sbom_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="conformance_sbom" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="conformance_sbom",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="conformance_sbom",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def conformance_sbom_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="conformance_sbom",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="conformance_sbom",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def conformance_sbom_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="conformance_sbom",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="conformance_sbom",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return conformance_sbom_team_plan("evidence_checklist","local exemplo",[{"label":"helper 1","role":"evidence_assistant","zone_label":"zona 1"},{"label":"log 1","role":"conformance_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_evidence_checklist","zone_label":"zona 1"},{"label":"registrar","kind":"conformance_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"certify_compliance","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

def canonical_conformance_report(report):
 if not isinstance(report,dict):return ''
 clean={str(k):v for k,v in report.items() if k not in ('signature','signer_role')}
 return json.dumps(clean,sort_keys=True,separators=(',',':'),ensure_ascii=False,default=str)
def sign_conformance_report_hmac(report,key,signer_role):
 """HMAC-sign a canonical report. Key is transient, never stored/echoed.

 This is a shared-secret integrity signature, not PKI certification.
 """
 import hmac as _hmac
 r=_guard(report,signer_role)
 if r:return r
 if not isinstance(report,dict) or not _clean(signer_role):return _result('yellow','verify',system='conformance_sbom',detail='report and signer role required',never=list(_NEVER))
 if isinstance(key,str):key=key.encode()
 if not isinstance(key,(bytes,bytearray)) or len(key)<16:return _result('yellow','verify',system='conformance_sbom',detail='signing key must be at least 16 bytes and is never stored',never=list(_NEVER))
 canonical=canonical_conformance_report(report);digest=hashlib.sha256(canonical.encode()).hexdigest();sig=_hmac.new(bytes(key),canonical.encode(),hashlib.sha256).hexdigest()
 return _result('green','report_signed_hmac',system='conformance_sbom',signer_role=_clean(signer_role),report_sha256=digest,signature_algorithm='HMAC-SHA256',signature=sig,certifies=False,note='integrity signature only; certifies nothing and key was not stored')
def verify_conformance_report_hmac(report,key,signature):
 import hmac as _hmac
 if isinstance(key,str):key=key.encode()
 if not isinstance(report,dict) or not isinstance(key,(bytes,bytearray)) or not isinstance(signature,str):return _result('yellow','verify',system='conformance_sbom',detail='report, key and signature required',never=list(_NEVER))
 expected=_hmac.new(bytes(key),canonical_conformance_report(report).encode(),hashlib.sha256).hexdigest();ok=_hmac.compare_digest(expected,signature)
 return _result('green' if ok else 'red','signature_verified' if ok else 'signature_mismatch',system='conformance_sbom',verified=ok,certifies=False,note='verification only; certifies nothing')
def build_sbom(components,project_label='GLOBAL AI AUTOMATION',version_label=''):
 """Build a CycloneDX-like SBOM dict from declared components/hashes."""
 r=_guard(components,project_label,version_label)
 if r:return r
 if not isinstance(components,list) or not components:return _result('yellow','verify',system='conformance_sbom',detail='components required',never=list(_NEVER))
 rows=[];verify=[];seen=set()
 for c in components:
  if not isinstance(c,dict):verify.append('component not record');continue
  name,ver,lic,sha=_clean(c.get('name')),_clean(c.get('version')),_clean(c.get('license')),_clean(c.get('sha256')).lower()
  if not name or name.lower() in seen:verify.append('duplicate/empty component')
  seen.add(name.lower())
  if not re.fullmatch(r'[0-9a-f]{64}',sha):verify.append(f'{name or "?"} sha256 must be 64 hex chars')
  rows.append({'type':'library','name':name,'version':ver,'licenses':[{'license':{'name':lic or 'NOASSERTION'}}],'hashes':[{'alg':'SHA-256','content':sha}]})
 sbom={'bomFormat':'CycloneDX','specVersion':'1.5','version':1,'metadata':{'component':{'type':'application','name':_clean(project_label),'version':_clean(version_label)}},'components':rows}
 level='yellow' if verify else 'green'
 return _result(level,'sbom_draft' if level=='green' else 'verify',system='conformance_sbom',sbom=sbom,verify=verify,sbom_sha256=_hash(sbom),note='declared components only; vulnerability/compliance not certified')

def run_all_tests():
 checks=[];c=conformance_sbom_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in CONFORMANCE_SBOM_SCENARIOS}=={"report","sbom"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=conformance_sbom_team_plan("evidence_checklist","x",[{"label":"other","role":"component_inventory_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"inventory_components","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=conformance_sbom_simulation_plan(p,events=[{"label":"e","kind":"signature_mismatch"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=conformance_sbom_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=conformance_sbom_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=conformance_sbom_team_plan("evidence_checklist","x",[{"label":"r","role":"evidence_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_evidence_checklist","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 _rep={"project":"demo","checks":3};_sig=sign_conformance_report_hmac(_rep,b"0123456789abcdef",signer_role="reviewer");checks.append(_sig["level"]=="green" and verify_conformance_report_hmac(_rep,b"0123456789abcdef",_sig["signature"])["verified"]);checks.append(build_sbom([{"name":"demo-lib","version":"1.0","license":"MIT","sha256":"a"*64}])["level"]=="green")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
