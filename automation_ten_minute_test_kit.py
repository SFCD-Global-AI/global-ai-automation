"""10-minute test kit + feedback (plan / simulation only).

Owner queue increment 62: Guided 10-minute kit per audience with 3 anonymous feedback questions; no account, payment or personal data, nothing published/contacted without consent. Domains guided_test and feedback kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: collect personal data; publish feedback without consent; promise rewards; contact testers without consent; alter test results; require account/payment; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1751.0"
__all__=["TEN_MINUTE_TEST_KIT_ROLES","TEN_MINUTE_TEST_KIT_SCENARIOS","TEN_MINUTE_TEST_KIT_TASK_KINDS","ten_minute_test_kit_catalog","ten_minute_test_kit_team_plan","ten_minute_test_kit_simulation_plan","ten_minute_test_kit_safety_gate_plan","ten_minute_test_kit_draft_plan","run_all_tests","build_ten_minute_test_kit","validate_feedback_submission"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
TEN_MINUTE_TEST_KIT_SCENARIOS=({'scenario': 'choose_task', 'domain': 'guided_test', 'label': 'Choose your task', 'first_human_action': 'tester chooses audience task'}, {'scenario': 'timer_plan', 'domain': 'guided_test', 'label': '10-minute timer plan', 'first_human_action': 'tester approves timer plan'}, {'scenario': 'accessibility_setup', 'domain': 'guided_test', 'label': 'Accessibility setup checklist', 'first_human_action': 'tester chooses reading settings'}, {'scenario': 'result_capture_labels', 'domain': 'guided_test', 'label': 'Result capture labels', 'first_human_action': 'tester declares result labels'}, {'scenario': 'feedback_triage', 'domain': 'feedback', 'label': 'Feedback triage labels', 'first_human_action': 'maintainer reviews feedback labels'}, {'scenario': 'anonymize_labels', 'domain': 'feedback', 'label': 'Anonymize feedback labels', 'first_human_action': 'maintainer checks anonymous labels'}, {'scenario': 'followup_draft', 'domain': 'feedback', 'label': 'Follow-up draft labels', 'first_human_action': 'maintainer approves draft'}, {'scenario': 'scoreboard_draft', 'domain': 'feedback', 'label': 'Scoreboard draft labels', 'first_human_action': 'maintainer reviews scoreboard draft'})
TEN_MINUTE_TEST_KIT_ROLES=({'role': 'choose_task_assistant', 'domain': 'guided_test', 'label': 'Choose task assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'timer_plan_assistant', 'domain': 'guided_test', 'label': 'Timer plan assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'accessibility_setup_assistant', 'domain': 'guided_test', 'label': 'Accessibility setup assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'result_capture_assistant', 'domain': 'guided_test', 'label': 'Result capture assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'feedback_triage_assistant', 'domain': 'feedback', 'label': 'Feedback triage assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'anonymize_assistant', 'domain': 'feedback', 'label': 'Anonymize assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'followup_draft_assistant', 'domain': 'feedback', 'label': 'Follow-up draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'scoreboard_draft_assistant', 'domain': 'feedback', 'label': 'Scoreboard draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'testkit_log_assistant', 'domain': 'both', 'label': 'Test kit log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'testkit_relay_assistant', 'domain': 'both', 'label': 'Test kit relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
TEN_MINUTE_TEST_KIT_TASK_KINDS=({'kind': 'choose_test_task', 'risk': 'green', 'domain': 'guided_test', 'roles': ['choose_task_assistant']}, {'kind': 'plan_ten_minute_timer', 'risk': 'green', 'domain': 'guided_test', 'roles': ['timer_plan_assistant']}, {'kind': 'check_accessibility_setup', 'risk': 'yellow', 'domain': 'guided_test', 'roles': ['accessibility_setup_assistant']}, {'kind': 'capture_result_labels', 'risk': 'green', 'domain': 'guided_test', 'roles': ['result_capture_assistant']}, {'kind': 'triage_feedback_labels', 'risk': 'yellow', 'domain': 'feedback', 'roles': ['feedback_triage_assistant']}, {'kind': 'anonymize_feedback_labels', 'risk': 'yellow', 'domain': 'feedback', 'roles': ['anonymize_assistant']}, {'kind': 'draft_feedback_followup', 'risk': 'yellow', 'domain': 'feedback', 'roles': ['followup_draft_assistant']}, {'kind': 'draft_test_scoreboard', 'risk': 'yellow', 'domain': 'feedback', 'roles': ['scoreboard_draft_assistant']}, {'kind': 'testkit_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['testkit_log_assistant', 'testkit_relay_assistant']}, {'kind': 'collect_personal_data', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'anonymous labels only'}, {'kind': 'publish_feedback_without_consent', 'risk': 'red', 'domain': 'feedback', 'roles': [], 'professional': 'tester consent required'}, {'kind': 'promise_reward', 'risk': 'red', 'domain': 'guided_test', 'roles': [], 'professional': 'never promise rewards'}, {'kind': 'contact_tester', 'risk': 'red', 'domain': 'feedback', 'roles': [], 'professional': 'only with explicit consent outside kit'}, {'kind': 'alter_test_results', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never alter results'}, {'kind': 'require_account_or_payment', 'risk': 'red', 'domain': 'guided_test', 'roles': [], 'professional': 'kit requires neither'})
_NEVER=['collect personal data', 'publish feedback without consent', 'promise rewards', 'contact testers without consent', 'alter test results', 'require account/payment', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'tester_confused': ('yellow', 'record confusion label; improve guide'), 'safety_concern_reported': ('red', 'maintainer reviews safety concern first'), 'contact_data_in_feedback': ('yellow', 'remove contact data; anonymous labels only'), 'accessibility_barrier': ('yellow', 'record barrier label and fix guide/demo'), 'test_blocked': ('yellow', 'record blocker label; no pressure on tester')}
_GATE_REQUIRED=('tester_voluntary', 'no_account_required', 'no_payment_required', 'anonymous_labels_only', 'consent_before_publishing', 'accessibility_checked', 'safety_concern_escalated', 'maintainer_reviews_feedback', 'privacy_review', 'local_law_checked')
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
def ten_minute_test_kit_catalog():return _result("green","catalog",system="ten_minute_test_kit",system_label="10-minute test kit + feedback (plan/simulation)",roles=[dict(r) for r in TEN_MINUTE_TEST_KIT_ROLES],scenarios=[dict(s) for s in TEN_MINUTE_TEST_KIT_SCENARIOS],task_kinds=[dict(t) for t in TEN_MINUTE_TEST_KIT_TASK_KINDS],cli="automation-toolkit ten-minute-test-kit",doc="TEN_MINUTE_TEST_KIT.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def ten_minute_test_kit_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in TEN_MINUTE_TEST_KIT_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="ten_minute_test_kit",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in TEN_MINUTE_TEST_KIT_ROLES}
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
 by={t["kind"]:t for t in TEN_MINUTE_TEST_KIT_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in TEN_MINUTE_TEST_KIT_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in TEN_MINUTE_TEST_KIT_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in TEN_MINUTE_TEST_KIT_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"ten_minute_test_kit","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def ten_minute_test_kit_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="ten_minute_test_kit" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="ten_minute_test_kit",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="ten_minute_test_kit",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def ten_minute_test_kit_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="ten_minute_test_kit",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="ten_minute_test_kit",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def ten_minute_test_kit_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="ten_minute_test_kit",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="ten_minute_test_kit",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return ten_minute_test_kit_team_plan("choose_task","local exemplo",[{"label":"helper 1","role":"choose_task_assistant","zone_label":"zona 1"},{"label":"log 1","role":"testkit_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"choose_test_task","zone_label":"zona 1"},{"label":"registrar","kind":"testkit_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"collect_personal_data","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

_TEST_AUDIENCES={'small_shop':'Loja pequena / Small shop','home_family':'Casa e família / Home & family','school':'Escola / School','health_caregiver':'Saúde e cuidador / Health & caregiver','farm':'Fazenda / Farm','accessibility':'Acessibilidade / Accessibility','disaster':'Desastre / Disaster plan','robot_owner':'Dono de robô / Robot owner'}
def build_ten_minute_test_kit(audience='home_family',language='pt'):
 """Build a 10-minute guided test kit; no account/payment/data required."""
 r=_guard(audience,language)
 if r:return r
 if audience not in _TEST_AUDIENCES:return _result('yellow','verify',system='ten_minute_test_kit',detail='known audience required',audiences=sorted(_TEST_AUDIENCES),never=list(_NEVER))
 steps=[{'minute':'0-2','task':'Open demo and choose your task / Abra a demo e escolha sua tarefa'},{'minute':'2-5','task':'Run green/yellow/red simulation / Rode a simulação verde/amarelo/vermelho'},{'minute':'5-8','task':'Try the approval stop / Teste o ponto de aprovação'},{'minute':'8-10','task':'Answer 3 feedback questions / Responda 3 perguntas'}]
 return _result('green','ten_minute_kit_ready',system='ten_minute_test_kit',audience=audience,audience_label=_TEST_AUDIENCES[audience],language=_clean(language) or 'pt',steps=steps,feedback_questions=['What did you test? / O que você testou?','What worked or confused you? / O que funcionou ou confundiu?','What should change first? / O que mudar primeiro?'],requires_account=False,requires_payment=False,collects_personal_data=False,note='guided test only; feedback is voluntary and anonymous labels only')
def validate_feedback_submission(feedback,consent_to_publish=False):
 """Validate anonymous feedback labels; never publishes or contacts anyone."""
 r=_guard(feedback)
 if r:return r
 if not isinstance(feedback,dict):return _result('yellow','verify',system='ten_minute_test_kit',detail='feedback required',never=list(_NEVER))
 verify=[];rows={}
 for field in ('tested','worked_or_confused','change_first'):
  value=_clean(feedback.get(field));rows[field]=value
  if not value:verify.append(f'{field} required')
  if re.search(r'[\w.+-]+@[\w-]+\.[\w.]+|\+?\d[\d\s().-]{7,}\d',value):verify.append(f'{field}: contact data refused; anonymous labels only')
 level='yellow' if verify else 'green'
 return _result(level,'feedback_ready_for_owner_review' if level=='green' else 'verify',system='ten_minute_test_kit',feedback=rows,verify=verify,consent_to_publish=consent_to_publish is True,published=False,note='owner reviews first; nothing published or sent here')

def run_all_tests():
 checks=[];c=ten_minute_test_kit_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in TEN_MINUTE_TEST_KIT_SCENARIOS}=={"guided_test","feedback"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=ten_minute_test_kit_team_plan("choose_task","x",[{"label":"other","role":"feedback_triage_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"triage_feedback_labels","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=ten_minute_test_kit_simulation_plan(p,events=[{"label":"e","kind":"safety_concern_reported"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=ten_minute_test_kit_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=ten_minute_test_kit_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=ten_minute_test_kit_team_plan("choose_task","x",[{"label":"r","role":"choose_task_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"choose_test_task","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 checks.append(build_ten_minute_test_kit("small_shop")["level"]=="green" and len(build_ten_minute_test_kit()["feedback_questions"])==3);checks.append(validate_feedback_submission({"tested":"demo","worked_or_confused":"approval stop","change_first":"bigger buttons"})["level"]=="green")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
