"""Release signing and badge freshness (plan / simulation only).

Refinement queue increment 69: Release signing (HMAC integrity with transient key, never stored, certifies nothing) and offline badge/PyPI freshness checklists; signing and badge freshness strictly apart, live status only when actually checked. Domains release_signing and badge_freshness kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: store signing keys/secrets; claim certification from a signature; publish releases automatically; fake badge/PyPI status; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1758.0"
__all__=["RELEASE_SIGNING_BADGES_ROLES","RELEASE_SIGNING_BADGES_SCENARIOS","RELEASE_SIGNING_BADGES_TASK_KINDS","release_signing_badges_catalog","release_signing_badges_team_plan","release_signing_badges_simulation_plan","release_signing_badges_safety_gate_plan","release_signing_badges_draft_plan","run_all_tests","build_release_signing_badges","validate_feedback_submission",'sign_release_manifest','verify_release_manifest','badge_freshness_checklist']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
RELEASE_SIGNING_BADGES_SCENARIOS=({'scenario': 'manifest_draft', 'domain': 'release_signing', 'label': 'Release manifest draft', 'first_human_action': 'maintainer declares files'}, {'scenario': 'hash_labels', 'domain': 'release_signing', 'label': 'Hash labels checklist', 'first_human_action': 'maintainer declares hashes'}, {'scenario': 'sign_manifest', 'domain': 'release_signing', 'label': 'Sign manifest draft', 'first_human_action': 'maintainer holds transient key'}, {'scenario': 'verify_manifest', 'domain': 'release_signing', 'label': 'Verify manifest draft', 'first_human_action': 'maintainer checks signature'}, {'scenario': 'badge_inventory', 'domain': 'badge_freshness', 'label': 'Badge inventory labels', 'first_human_action': 'maintainer declares badges'}, {'scenario': 'badge_freshness', 'domain': 'badge_freshness', 'label': 'Badge freshness checklist', 'first_human_action': 'maintainer checks live pages'}, {'scenario': 'pypi_alignment', 'domain': 'badge_freshness', 'label': 'PyPI alignment checklist', 'first_human_action': 'maintainer checks PyPI page'}, {'scenario': 'release_notes_check', 'domain': 'badge_freshness', 'label': 'Release notes checklist', 'first_human_action': 'maintainer approves notes'})
RELEASE_SIGNING_BADGES_ROLES=({'role': 'manifest_draft_assistant', 'domain': 'release_signing', 'label': 'Release manifest draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'hash_labels_assistant', 'domain': 'release_signing', 'label': 'Hash labels checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'sign_manifest_assistant', 'domain': 'release_signing', 'label': 'Sign manifest draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'verify_manifest_assistant', 'domain': 'release_signing', 'label': 'Verify manifest draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'badge_inventory_assistant', 'domain': 'badge_freshness', 'label': 'Badge inventory labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'badge_freshness_assistant', 'domain': 'badge_freshness', 'label': 'Badge freshness checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'pypi_alignment_assistant', 'domain': 'badge_freshness', 'label': 'PyPI alignment checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'release_notes_check_assistant', 'domain': 'badge_freshness', 'label': 'Release notes checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'release_log_assistant', 'domain': 'both', 'label': 'Release log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'release_relay_assistant', 'domain': 'both', 'label': 'Release relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
RELEASE_SIGNING_BADGES_TASK_KINDS=({'kind': 'draft_release_manifest', 'risk': 'green', 'domain': 'release_signing', 'roles': ['manifest_draft_assistant']}, {'kind': 'label_file_hashes', 'risk': 'green', 'domain': 'release_signing', 'roles': ['hash_labels_assistant']}, {'kind': 'sign_release_manifest', 'risk': 'yellow', 'domain': 'release_signing', 'roles': ['sign_manifest_assistant']}, {'kind': 'verify_release_manifest', 'risk': 'yellow', 'domain': 'release_signing', 'roles': ['verify_manifest_assistant']}, {'kind': 'inventory_badges', 'risk': 'green', 'domain': 'badge_freshness', 'roles': ['badge_inventory_assistant']}, {'kind': 'check_badge_freshness', 'risk': 'yellow', 'domain': 'badge_freshness', 'roles': ['badge_freshness_assistant']}, {'kind': 'check_pypi_alignment', 'risk': 'yellow', 'domain': 'badge_freshness', 'roles': ['pypi_alignment_assistant']}, {'kind': 'check_release_notes', 'risk': 'green', 'domain': 'badge_freshness', 'roles': ['release_notes_check_assistant']}, {'kind': 'release_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['release_log_assistant', 'release_relay_assistant']}, {'kind': 'store_signing_key', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never store keys'}, {'kind': 'claim_certified_release', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'signing proves integrity only'}, {'kind': 'publish_release', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'maintainer/owner decision only'}, {'kind': 'fake_badge_status', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'only live-checked status'})
_NEVER=['store signing keys/secrets', 'claim certification from a signature', 'publish releases automatically', 'fake badge/PyPI status', 'buy/sell/pay/send/delete']
_EVENTS={'signature_mismatch': ('red', 'stop; do not publish, maintainer investigates'), 'badge_stale': ('yellow', 'record stale label; fix docs then re-check live'), 'pypi_version_mismatch': ('yellow', 'record mismatch; maintainer decides release step')}
_GATE_REQUIRED=('maintainer_named', 'transient_key_only', 'hashes_declared', 'live_pages_checked', 'no_certification_claim', 'labels_only', 'accessibility_checked', 'local_law_checked', 'privacy_review', 'owner_approved')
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
def release_signing_badges_catalog():return _result("green","catalog",system="release_signing_badges",system_label="Release signing and badge freshness (plan/simulation)",roles=[dict(r) for r in RELEASE_SIGNING_BADGES_ROLES],scenarios=[dict(s) for s in RELEASE_SIGNING_BADGES_SCENARIOS],task_kinds=[dict(t) for t in RELEASE_SIGNING_BADGES_TASK_KINDS],cli="automation-toolkit release-signing-badges",doc="RELEASE_SIGNING_BADGES.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def release_signing_badges_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in RELEASE_SIGNING_BADGES_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="release_signing_badges",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in RELEASE_SIGNING_BADGES_ROLES}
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
 by={t["kind"]:t for t in RELEASE_SIGNING_BADGES_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in RELEASE_SIGNING_BADGES_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in RELEASE_SIGNING_BADGES_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in RELEASE_SIGNING_BADGES_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"release_signing_badges","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def release_signing_badges_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="release_signing_badges" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="release_signing_badges",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="release_signing_badges",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def release_signing_badges_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="release_signing_badges",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="release_signing_badges",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def release_signing_badges_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="release_signing_badges",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="release_signing_badges",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return release_signing_badges_team_plan("manifest_draft","local exemplo",[{"label":"helper 1","role":"manifest_draft_assistant","zone_label":"zona 1"},{"label":"log 1","role":"release_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_release_manifest","zone_label":"zona 1"},{"label":"registrar","kind":"release_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"store_signing_key","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


import hmac as _hmac
def sign_release_manifest(manifest=None,transient_key=''):
 r=_guard(manifest)
 if r:return r
 if not isinstance(manifest,dict) or not manifest or not isinstance(transient_key,str) or len(transient_key)<8:return _result('yellow','verify',system='release_signing_badges',detail='manifest and transient key (8+ chars, never stored) required',never=list(_NEVER))
 canon=json.dumps(manifest,sort_keys=True,default=str).encode()
 sig=_hmac.new(transient_key.encode(),canon,hashlib.sha256).hexdigest()
 return _result('green','manifest_signed',system='release_signing_badges',manifest_hash=hashlib.sha256(canon).hexdigest(),signature=sig,key_stored=False,certifies=False,note='integrity only; maintainer publishes')
def verify_release_manifest(manifest=None,signature='',transient_key=''):
 signed=sign_release_manifest(manifest,transient_key)
 if signed['level']!='green':return signed
 ok=_hmac.compare_digest(signed['signature'],_clean(signature))
 return _result('green' if ok else 'red','signature_verified' if ok else 'signature_mismatch',system='release_signing_badges',verified=ok,note='mismatch means stop and investigate')
def badge_freshness_checklist(declared=None):
 rows=[{'badge':_clean(x),'check':'open live badge/page and compare version/test count','status':'not_checked_here'} for x in declared or [] if isinstance(x,str) and _clean(x)][:20]
 return _result('green' if rows else 'yellow','badge_checklist',system='release_signing_badges',badges=rows,network_opened=False,note='offline checklist; status is only true after a live check')

def run_all_tests():
 checks=[];c=release_signing_badges_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in RELEASE_SIGNING_BADGES_SCENARIOS}=={'release_signing','badge_freshness'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=release_signing_badges_team_plan("manifest_draft","x",[{"label":"other","role":"badge_inventory_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"inventory_badges","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=release_signing_badges_simulation_plan(p,events=[{"label":"e","kind":"signature_mismatch"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=release_signing_badges_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=release_signing_badges_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=release_signing_badges_team_plan("manifest_draft","x",[{"label":"r","role":"manifest_draft_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_release_manifest","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
