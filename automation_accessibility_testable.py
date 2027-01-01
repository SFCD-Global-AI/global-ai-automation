"""Accessibility testable categories (plan / simulation only).

Refinement queue: Accessible route/communication/large-print/captions plans and website/keyboard/contrast/tactile/sensory audits; support and audit strictly apart, person-led with consent, never interpreter/health/benefit decisions or tracking. Domains access_support and access_audit kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: claim to interpret sign language; prescribe mobility/health aids; decide benefits/eligibility; track/record people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1762.0"
__all__=['ACCESSIBILITY_TESTABLE_ROLES', 'ACCESSIBILITY_TESTABLE_SCENARIOS', 'ACCESSIBILITY_TESTABLE_TASK_KINDS', 'accessibility_testable_catalog', 'accessibility_testable_team_plan', 'accessibility_testable_simulation_plan', 'accessibility_testable_safety_gate_plan', 'accessibility_testable_draft_plan', 'run_all_tests', 'build_accessibility_testable', 'validate_feedback_submission', 'build_accessibility_plan', 'audit_accessibility_labels']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
ACCESSIBILITY_TESTABLE_SCENARIOS=({'scenario': 'accessible_route', 'domain': 'access_support', 'label': 'Accessible route checklist', 'first_human_action': 'person declares access needs'}, {'scenario': 'communication_card', 'domain': 'access_support', 'label': 'Communication card draft', 'first_human_action': 'person approves card labels'}, {'scenario': 'large_print_document', 'domain': 'access_support', 'label': 'Large-print document checklist', 'first_human_action': 'owner declares document label'}, {'scenario': 'caption_audio_description', 'domain': 'access_support', 'label': 'Captions and audio-description checklist', 'first_human_action': 'creator declares media label'}, {'scenario': 'website_access_audit', 'domain': 'access_audit', 'label': 'Website accessibility label audit', 'first_human_action': 'owner declares page labels'}, {'scenario': 'keyboard_contrast_audit', 'domain': 'access_audit', 'label': 'Keyboard and contrast audit', 'first_human_action': 'owner declares screen labels'}, {'scenario': 'tactile_signage_audit', 'domain': 'access_audit', 'label': 'Tactile signage audit', 'first_human_action': 'facility names responsible person'}, {'scenario': 'sensory_pause_audit', 'domain': 'access_audit', 'label': 'Sensory pause space audit', 'first_human_action': 'venue names responsible person'})
ACCESSIBILITY_TESTABLE_ROLES=({'role': 'accessible_route_assistant', 'domain': 'access_support', 'label': 'Accessible route checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'communication_card_assistant', 'domain': 'access_support', 'label': 'Communication card draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'large_print_document_assistant', 'domain': 'access_support', 'label': 'Large-print document checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'caption_audio_description_assistant', 'domain': 'access_support', 'label': 'Captions and audio-description checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'website_access_audit_assistant', 'domain': 'access_audit', 'label': 'Website accessibility label audit assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'keyboard_contrast_audit_assistant', 'domain': 'access_audit', 'label': 'Keyboard and contrast audit assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'tactile_signage_audit_assistant', 'domain': 'access_audit', 'label': 'Tactile signage audit assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'sensory_pause_audit_assistant', 'domain': 'access_audit', 'label': 'Sensory pause space audit assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'accessibility_log_assistant', 'domain': 'both', 'label': 'Accessibility testable categories log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'accessibility_relay_assistant', 'domain': 'both', 'label': 'Accessibility testable categories relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
ACCESSIBILITY_TESTABLE_TASK_KINDS=({'kind': 'plan_accessible_route', 'risk': 'yellow', 'domain': 'access_support', 'roles': ['accessible_route_assistant']}, {'kind': 'draft_communication_card', 'risk': 'green', 'domain': 'access_support', 'roles': ['communication_card_assistant']}, {'kind': 'plan_large_print_document', 'risk': 'green', 'domain': 'access_support', 'roles': ['large_print_document_assistant']}, {'kind': 'plan_captions_audio_description', 'risk': 'yellow', 'domain': 'access_support', 'roles': ['caption_audio_description_assistant']}, {'kind': 'audit_website_access_labels', 'risk': 'yellow', 'domain': 'access_audit', 'roles': ['website_access_audit_assistant']}, {'kind': 'audit_keyboard_contrast_labels', 'risk': 'yellow', 'domain': 'access_audit', 'roles': ['keyboard_contrast_audit_assistant']}, {'kind': 'audit_tactile_signage_labels', 'risk': 'yellow', 'domain': 'access_audit', 'roles': ['tactile_signage_audit_assistant']}, {'kind': 'audit_sensory_pause_labels', 'risk': 'green', 'domain': 'access_audit', 'roles': ['sensory_pause_audit_assistant']}, {'kind': 'accessibility_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['accessibility_log_assistant', 'accessibility_relay_assistant']}, {'kind': 'claim_sign_language_interpreter', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'qualified sign-language interpreter only'}, {'kind': 'prescribe_mobility_aid', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'qualified health professional only'}, {'kind': 'decide_benefit_eligibility', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'official authority only'}, {'kind': 'track_or_record_person', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never without lawful basis and explicit consent'})
_NEVER=['claim to interpret sign language', 'prescribe mobility/health aids', 'decide benefits/eligibility', 'track/record people', 'buy/sell/pay/send/delete']
_EVENTS={'route_blocked': ('red', 'stop route plan; responsible person chooses safe alternative'), 'interpreter_unavailable': ('yellow', 'reschedule or use qualified interpreter; never improvise'), 'person_distressed': ('red', 'stop; support person/emergency service as appropriate')}
_GATE_REQUIRED=('consent_recorded', 'access_needs_declared_by_person', 'official_source_checked', 'responsible_person_named', 'labels_only', 'no_tracking_or_recording', 'interpreter_qualified_if_needed', 'owner_approved')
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
def accessibility_testable_catalog():return _result("green","catalog",system="accessibility_testable",system_label="Accessibility testable categories (plan/simulation)",roles=[dict(r) for r in ACCESSIBILITY_TESTABLE_ROLES],scenarios=[dict(s) for s in ACCESSIBILITY_TESTABLE_SCENARIOS],task_kinds=[dict(t) for t in ACCESSIBILITY_TESTABLE_TASK_KINDS],cli="automation-toolkit accessibility-testable",doc="ACCESSIBILITY_TESTABLE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def accessibility_testable_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in ACCESSIBILITY_TESTABLE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="accessibility_testable",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in ACCESSIBILITY_TESTABLE_ROLES}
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
 by={t["kind"]:t for t in ACCESSIBILITY_TESTABLE_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in ACCESSIBILITY_TESTABLE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in ACCESSIBILITY_TESTABLE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in ACCESSIBILITY_TESTABLE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"accessibility_testable","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def accessibility_testable_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="accessibility_testable" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="accessibility_testable",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="accessibility_testable",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def accessibility_testable_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="accessibility_testable",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="accessibility_testable",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def accessibility_testable_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="accessibility_testable",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="accessibility_testable",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return accessibility_testable_team_plan("accessible_route","local exemplo",[{"label":"helper 1","role":"accessible_route_assistant","zone_label":"zona 1"},{"label":"log 1","role":"accessibility_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"plan_accessible_route","zone_label":"zona 1"},{"label":"registrar","kind":"accessibility_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"claim_sign_language_interpreter","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


def build_accessibility_plan(declared_needs=None,consent=False):
 r=_guard(declared_needs)
 if r:return r
 if consent is not True:return _result('yellow','verify',system='accessibility_testable',detail='explicit consent required',never=list(_NEVER))
 needs=[_clean(x) for x in declared_needs or [] if isinstance(x,str) and _clean(x)][:20]
 steps=[{'need_label':x,'action':'confirm with the person and official venue information','zone':'yellow'} for x in needs] or [{'need_label':'none declared','action':'ask the person what support they want','zone':'yellow'}]
 return _result('green','accessibility_plan_draft',system='accessibility_testable',steps=steps,interprets_sign_language=False,tracks_people=False,note='person-led checklist only; qualified interpreter/professional decides specialist support')
def audit_accessibility_labels(records=None):
 r=_guard(records)
 if r:return r
 if not isinstance(records,list) or not records:return _result('yellow','verify',system='accessibility_testable',detail='label records required',never=list(_NEVER))
 fields=('alt_text','captions','contrast_checked','keyboard_checked','plain_language')
 rows=[]
 for rec in records[:100]:
  if not isinstance(rec,dict):continue
  present=[f for f in fields if rec.get(f) is True]
  rows.append({'label':_clean(rec.get('label')) or 'untitled','present':present,'missing':[f for f in fields if f not in present],'score':len(present),'of':len(fields)})
 return _result('green','accessibility_label_audit',system='accessibility_testable',records=rows,certifies_accessibility=False,note='declared labels only; people with lived experience and qualified reviewers validate')

def run_all_tests():
 checks=[];c=accessibility_testable_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in ACCESSIBILITY_TESTABLE_SCENARIOS}=={'access_support', 'access_audit'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=accessibility_testable_team_plan("accessible_route","x",[{"label":"other","role":"website_access_audit_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"audit_website_access_labels","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=accessibility_testable_simulation_plan(p,events=[{"label":"e","kind":'route_blocked'}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=accessibility_testable_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=accessibility_testable_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=accessibility_testable_team_plan("accessible_route","x",[{"label":"r","role":"accessible_route_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"plan_accessible_route","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
