"""Native language review queue (plan / simulation only).

Refinement queue increment 68: Native language review queue with honest counts (reviewed only when documented), priority by declared speakers, phrase/sign-language packets; queue and packet strictly apart, never claim native-reviewed without review. Domains review_queue and review_packet kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: claim native-reviewed without documented review; machine-translate sign languages; publish reviewer personal data; contact speakers without consent; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1757.0"
__all__=["LANGUAGE_REVIEW_ROLES","LANGUAGE_REVIEW_SCENARIOS","LANGUAGE_REVIEW_TASK_KINDS","language_review_catalog","language_review_team_plan","language_review_simulation_plan","language_review_safety_gate_plan","language_review_draft_plan","run_all_tests","build_language_review","validate_feedback_submission",'prioritize_language_review','build_review_packet']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
LANGUAGE_REVIEW_SCENARIOS=({'scenario': 'priority_queue', 'domain': 'review_queue', 'label': 'Review priority queue draft', 'first_human_action': 'maintainer declares languages'}, {'scenario': 'speaker_invite_draft', 'domain': 'review_queue', 'label': 'Native speaker invite draft', 'first_human_action': 'maintainer approves invite'}, {'scenario': 'phrase_packet', 'domain': 'review_queue', 'label': 'Phrase packet draft', 'first_human_action': 'maintainer declares phrases'}, {'scenario': 'sign_language_packet', 'domain': 'review_queue', 'label': 'Sign language interpreter packet', 'first_human_action': 'qualified interpreter named'}, {'scenario': 'review_checklist', 'domain': 'review_packet', 'label': 'Review checklist draft', 'first_human_action': 'reviewer consents'}, {'scenario': 'correction_triage', 'domain': 'review_packet', 'label': 'Correction triage labels', 'first_human_action': 'maintainer reviews'}, {'scenario': 'credit_labels', 'domain': 'review_packet', 'label': 'Reviewer credit labels', 'first_human_action': 'reviewer consents to credit'}, {'scenario': 'release_notes_draft', 'domain': 'review_packet', 'label': 'Language release notes draft', 'first_human_action': 'maintainer approves'})
LANGUAGE_REVIEW_ROLES=({'role': 'priority_queue_assistant', 'domain': 'review_queue', 'label': 'Review priority queue draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'speaker_invite_draft_assistant', 'domain': 'review_queue', 'label': 'Native speaker invite draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'phrase_packet_assistant', 'domain': 'review_queue', 'label': 'Phrase packet draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'sign_language_packet_assistant', 'domain': 'review_queue', 'label': 'Sign language interpreter packet assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'review_checklist_assistant', 'domain': 'review_packet', 'label': 'Review checklist draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'correction_triage_assistant', 'domain': 'review_packet', 'label': 'Correction triage labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'credit_labels_assistant', 'domain': 'review_packet', 'label': 'Reviewer credit labels assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'release_notes_draft_assistant', 'domain': 'review_packet', 'label': 'Language release notes draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'language_log_assistant', 'domain': 'both', 'label': 'Language log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'language_relay_assistant', 'domain': 'both', 'label': 'Language relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
LANGUAGE_REVIEW_TASK_KINDS=({'kind': 'draft_priority_queue', 'risk': 'green', 'domain': 'review_queue', 'roles': ['priority_queue_assistant']}, {'kind': 'draft_speaker_invite', 'risk': 'yellow', 'domain': 'review_queue', 'roles': ['speaker_invite_draft_assistant']}, {'kind': 'draft_phrase_packet', 'risk': 'green', 'domain': 'review_queue', 'roles': ['phrase_packet_assistant']}, {'kind': 'draft_sign_packet', 'risk': 'yellow', 'domain': 'review_queue', 'roles': ['sign_language_packet_assistant']}, {'kind': 'draft_review_checklist', 'risk': 'green', 'domain': 'review_packet', 'roles': ['review_checklist_assistant']}, {'kind': 'triage_corrections', 'risk': 'yellow', 'domain': 'review_packet', 'roles': ['correction_triage_assistant']}, {'kind': 'label_reviewer_credit', 'risk': 'green', 'domain': 'review_packet', 'roles': ['credit_labels_assistant']}, {'kind': 'draft_release_notes', 'risk': 'green', 'domain': 'review_packet', 'roles': ['release_notes_draft_assistant']}, {'kind': 'language_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['language_log_assistant', 'language_relay_assistant']}, {'kind': 'claim_native_reviewed', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'only after documented native review'}, {'kind': 'machine_translate_sign_language', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'qualified interpreter only'}, {'kind': 'publish_reviewer_data', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'only with explicit consent'}, {'kind': 'pay_without_approval', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner approval required'})
_NEVER=['claim native-reviewed without documented review', 'machine-translate sign languages', 'publish reviewer personal data', 'contact speakers without consent', 'buy/sell/pay/send/delete']
_EVENTS={'reviewer_withdraws': ('yellow', 'stop packet; respect withdrawal'), 'unsafe_translation_found': ('red', 'stop release; maintainer + native reviewer fix'), 'dialect_dispute': ('yellow', 'record variants; native reviewers decide')}
_GATE_REQUIRED=('maintainer_named', 'reviewer_consent', 'no_personal_data', 'honest_counts', 'interpreter_for_sign_languages', 'labels_only', 'accessibility_checked', 'local_law_checked', 'privacy_review', 'owner_approved')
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
def language_review_catalog():return _result("green","catalog",system="language_review",system_label="Native language review queue (plan/simulation)",roles=[dict(r) for r in LANGUAGE_REVIEW_ROLES],scenarios=[dict(s) for s in LANGUAGE_REVIEW_SCENARIOS],task_kinds=[dict(t) for t in LANGUAGE_REVIEW_TASK_KINDS],cli="automation-toolkit language-review",doc="LANGUAGE_REVIEW.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def language_review_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in LANGUAGE_REVIEW_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="language_review",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in LANGUAGE_REVIEW_ROLES}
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
 by={t["kind"]:t for t in LANGUAGE_REVIEW_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in LANGUAGE_REVIEW_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in LANGUAGE_REVIEW_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in LANGUAGE_REVIEW_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"language_review","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def language_review_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="language_review" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="language_review",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="language_review",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def language_review_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="language_review",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="language_review",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def language_review_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="language_review",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="language_review",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return language_review_team_plan("priority_queue","local exemplo",[{"label":"helper 1","role":"priority_queue_assistant","zone_label":"zona 1"},{"label":"log 1","role":"language_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_priority_queue","zone_label":"zona 1"},{"label":"registrar","kind":"language_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"claim_native_reviewed","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


def prioritize_language_review(languages=None):
 r=_guard(languages)
 if r:return r
 if not isinstance(languages,list) or not languages:return _result('yellow','verify',system='language_review',detail='language records required',never=list(_NEVER))
 rows=[];reviewed=0
 for x in languages[:300]:
  if not isinstance(x,dict):continue
  ok=x.get('native_reviewed') is True;reviewed+=1 if ok else 0
  rows.append({'language':_clean(x.get('language')),'speakers_declared':_num(x.get('speakers')) or 0,'native_reviewed':ok})
 rows.sort(key=lambda z:(z['native_reviewed'],-z['speakers_declared']))
 return _result('green','language_review_queue',system='language_review',queue=rows,reviewed_count=reviewed,total=len(rows),note='honest count: reviewed only when documented native review exists')
def build_review_packet(language='pt',phrases=None):
 r=_guard(language,phrases)
 if r:return r
 items=[_clean(x) for x in phrases or [] if isinstance(x,str) and _clean(x)][:50]
 if not _clean(language) or not items:return _result('yellow','verify',system='language_review',detail='language and phrases required',never=list(_NEVER))
 return _result('green','review_packet_draft',system='language_review',language=_clean(language),phrases=items,questions=['natural?','respectful?','clear for a beginner?'],note='packet draft; native reviewer decides corrections')

def run_all_tests():
 checks=[];c=language_review_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in LANGUAGE_REVIEW_SCENARIOS}=={'review_queue','review_packet'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=language_review_team_plan("priority_queue","x",[{"label":"other","role":"review_checklist_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"draft_review_checklist","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=language_review_simulation_plan(p,events=[{"label":"e","kind":"unsafe_translation_found"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=language_review_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=language_review_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=language_review_team_plan("priority_queue","x",[{"label":"r","role":"priority_queue_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_priority_queue","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
