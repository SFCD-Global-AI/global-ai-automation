"""Personal finance assistant (plan / simulation only).

Owner queue increment 46: budget planning and debt/goal preparation kept strictly apart; owner decides, nothing paid/invested/borrowed. Domains budget and debt_goals
kept strictly apart. Plan/checklist/draft only; a named
responsible person is always in charge. Never: invest/trade; pay bills/debts; borrow/take loans; sign contracts; share bank credentials/codes; promise returns/profit.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1735.0"
__all__=["PERSONAL_FINANCE_ROLES","PERSONAL_FINANCE_SCENARIOS","PERSONAL_FINANCE_TASK_KINDS","personal_finance_catalog","personal_finance_team_plan","personal_finance_simulation_plan","personal_finance_safety_gate_plan","personal_finance_draft_plan","run_all_tests"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
PERSONAL_FINANCE_SCENARIOS=({'scenario': 'monthly_budget_draft', 'domain': 'budget', 'label': 'Monthly budget draft (declared amounts)', 'first_human_action': 'owner declares income/expenses labels'}, {'scenario': 'bill_due_reminders', 'domain': 'budget', 'label': 'Bill due reminders (labels/dates)', 'first_human_action': 'owner confirms bills labels, no account numbers'}, {'scenario': 'spending_review_log', 'domain': 'budget', 'label': 'Spending review log (categories)', 'first_human_action': 'owner records category totals'}, {'scenario': 'subscription_review', 'domain': 'budget', 'label': 'Subscription review checklist', 'first_human_action': 'owner confirms subscriptions labels'}, {'scenario': 'debt_payoff_plan_draft', 'domain': 'debt_goals', 'label': 'Debt payoff plan draft (declared debts)', 'first_human_action': 'owner declares debts; bank/creditor confirms'}, {'scenario': 'savings_goal_plan', 'domain': 'debt_goals', 'label': 'Savings goal plan (declared target)', 'first_human_action': 'owner confirms goal and timeline'}, {'scenario': 'emergency_fund_plan', 'domain': 'debt_goals', 'label': 'Emergency fund plan draft', 'first_human_action': 'owner confirms essential expenses'}, {'scenario': 'negotiation_preparation', 'domain': 'debt_goals', 'label': 'Debt negotiation preparation notes', 'first_human_action': 'owner prepares; creditor decides offer'})
PERSONAL_FINANCE_ROLES=({'role': 'budget_draft_assistant', 'domain': 'budget', 'label': 'Budget draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'bill_reminder_assistant', 'domain': 'budget', 'label': 'Bill reminder assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'spending_log_assistant', 'domain': 'budget', 'label': 'Spending log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'subscription_review_assistant', 'domain': 'budget', 'label': 'Subscription review assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'debt_plan_assistant', 'domain': 'debt_goals', 'label': 'Debt plan assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'savings_goal_assistant', 'domain': 'debt_goals', 'label': 'Savings goal assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'emergency_fund_assistant', 'domain': 'debt_goals', 'label': 'Emergency fund assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'negotiation_prep_assistant', 'domain': 'debt_goals', 'label': 'Negotiation preparation assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'finance_log_assistant', 'domain': 'both', 'label': 'Finance log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'finance_relay_assistant', 'domain': 'both', 'label': 'Finance relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
PERSONAL_FINANCE_TASK_KINDS=({'kind': 'draft_monthly_budget', 'risk': 'green', 'domain': 'budget', 'roles': ['budget_draft_assistant']}, {'kind': 'remind_bills_due', 'risk': 'green', 'domain': 'budget', 'roles': ['bill_reminder_assistant']}, {'kind': 'log_spending_categories', 'risk': 'green', 'domain': 'budget', 'roles': ['spending_log_assistant']}, {'kind': 'review_subscriptions', 'risk': 'yellow', 'domain': 'budget', 'roles': ['subscription_review_assistant']}, {'kind': 'draft_debt_payoff_plan', 'risk': 'yellow', 'domain': 'debt_goals', 'roles': ['debt_plan_assistant']}, {'kind': 'plan_savings_goal', 'risk': 'green', 'domain': 'debt_goals', 'roles': ['savings_goal_assistant']}, {'kind': 'plan_emergency_fund', 'risk': 'green', 'domain': 'debt_goals', 'roles': ['emergency_fund_assistant']}, {'kind': 'prepare_negotiation_notes', 'risk': 'yellow', 'domain': 'debt_goals', 'roles': ['negotiation_prep_assistant']}, {'kind': 'finance_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['finance_log_assistant', 'finance_relay_assistant']}, {'kind': 'invest_or_trade', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner with licensed adviser; never executed here'}, {'kind': 'pay_bill_or_debt', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner in own bank only'}, {'kind': 'borrow_or_take_loan', 'risk': 'red', 'domain': 'debt_goals', 'roles': [], 'professional': 'owner + lender; never by plan'}, {'kind': 'sign_contract', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner after reading; lawyer if unsure'}, {'kind': 'share_bank_credentials', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never share passwords/codes'}, {'kind': 'promise_returns', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never promise profit'}, {'kind': 'tax_filing_decision', 'risk': 'red', 'domain': 'budget', 'roles': [], 'professional': 'named accountant'})
_NEVER=['invest/trade', 'pay bills/debts', 'borrow/take loans', 'sign contracts', 'share bank credentials/codes', 'promise returns/profit', 'file taxes', 'mix budget and debt/goals domains', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'unknown_charge_alert': ('red', 'contact bank now via official channel'), 'debt_collection_threat': ('yellow', 'keep records; consumer-protection guidance'), 'income_loss': ('yellow', 're-plan essentials; owner decides cuts'), 'unexpected_large_bill': ('yellow', 'verify with issuer official channel before paying'), 'interest_rate_change_notice': ('yellow', 'owner reads official notice; re-plan draft')}
_GATE_REQUIRED=('owner_named_and_approved', 'amounts_declared_by_owner', 'no_account_numbers_or_codes', 'official_sources_for_rates', 'creditor_terms_read', 'emergency_essentials_first', 'licensed_adviser_if_investing', 'consumer_rights_checked', 'privacy_review', 'local_law_checked')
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
  if _SECRET_RE.search(t):return _result("red","refused",detail="secret refused, never echoed",never=_NEVER)
  if t.strip() and not _decision.robust_refusal_check(t).get("allowed",False):return _result("red","refused",detail="dangerous request refused",never=_NEVER)
def _clean(v):return str(v).strip()[:120] if isinstance(v,str) else ""
def _num(v):return float(v) if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) else None
def _hash(p):return hashlib.sha256(json.dumps(p,sort_keys=True,default=str).encode()).hexdigest()
def personal_finance_catalog():return _result("green","catalog",system="personal_finance",system_label="Personal finance assistant (plan/simulation)",roles=[dict(r) for r in PERSONAL_FINANCE_ROLES],scenarios=[dict(s) for s in PERSONAL_FINANCE_SCENARIOS],task_kinds=[dict(t) for t in PERSONAL_FINANCE_TASK_KINDS],cli="automation-toolkit personal-finance",doc="PERSONAL_FINANCE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def personal_finance_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in PERSONAL_FINANCE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="personal_finance",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in PERSONAL_FINANCE_ROLES}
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
 by={t["kind"]:t for t in PERSONAL_FINANCE_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in PERSONAL_FINANCE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in PERSONAL_FINANCE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in PERSONAL_FINANCE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"personal_finance","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def personal_finance_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="personal_finance" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="personal_finance",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="personal_finance",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def personal_finance_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="personal_finance",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="personal_finance",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def personal_finance_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="personal_finance",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="personal_finance",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return personal_finance_team_plan("monthly_budget_draft","casa exemplo",[{"label":"helper 1","role":"budget_draft_assistant","zone_label":"zona 1"},{"label":"log 1","role":"finance_log_assistant","zone_label":"base"}],[{"label":"rascunhar orcamento","kind":"draft_monthly_budget","zone_label":"zona 1"},{"label":"registrar financas","kind":"finance_count_log","zone_label":"base","depends_on":["rascunhar orcamento"]},{"label":"investir","kind":"invest_or_trade","zone_label":"zona 1","depends_on":["rascunhar orcamento"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)
def run_all_tests():
 checks=[];c=personal_finance_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in PERSONAL_FINANCE_SCENARIOS}=={"budget","debt_goals"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=personal_finance_team_plan("monthly_budget_draft","x",[{"label":"other","role":"debt_plan_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"draft_debt_payoff_plan","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=personal_finance_simulation_plan(p,events=[{"label":"e","kind":"unknown_charge_alert"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=personal_finance_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=personal_finance_draft_plan([{"material_label":"contas rotuladas","quantity":5,"unit_label":"contas","zone_label":"mes atual","destination_label":"revisao do dono","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["contas"]==5)
 refused=personal_finance_team_plan("monthly_budget_draft","x",[{"label":"r","role":"budget_draft_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_monthly_budget","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
