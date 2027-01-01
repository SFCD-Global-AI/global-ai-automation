"""Small shops testable categories (plan / simulation only).

Refinement queue: Shelf/queue/sign/accessible-counter front-of-shop and stock/order-draft/cash-close/expiry back-of-shop; front and back strictly apart, never buying/paying/tax/charging. Domains shop_front and shop_back kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: buy/pay suppliers; decide tax/accounting; charge customers; sell expired goods; send/delete customer data.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1765.0"
__all__=['SMALL_SHOPS_TESTABLE_ROLES', 'SMALL_SHOPS_TESTABLE_SCENARIOS', 'SMALL_SHOPS_TESTABLE_TASK_KINDS', 'small_shops_testable_catalog', 'small_shops_testable_team_plan', 'small_shops_testable_simulation_plan', 'small_shops_testable_safety_gate_plan', 'small_shops_testable_draft_plan', 'run_all_tests', 'build_small_shops_testable', 'validate_feedback_submission', 'shelf_replenishment_draft', 'cash_close_checklist']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
SMALL_SHOPS_TESTABLE_SCENARIOS=({'scenario': 'shelf_replenishment', 'domain': 'shop_front', 'label': 'Shelf replenishment draft', 'first_human_action': 'owner declares shelf labels'}, {'scenario': 'customer_queue', 'domain': 'shop_front', 'label': 'Customer queue label checklist', 'first_human_action': 'owner declares service point'}, {'scenario': 'opening_hours_sign', 'domain': 'shop_front', 'label': 'Opening-hours sign draft', 'first_human_action': 'owner declares hours'}, {'scenario': 'accessible_counter', 'domain': 'shop_front', 'label': 'Accessible counter checklist', 'first_human_action': 'owner names responsible person'}, {'scenario': 'stock_count', 'domain': 'shop_back', 'label': 'Stock count draft', 'first_human_action': 'owner declares item labels'}, {'scenario': 'supplier_order_draft', 'domain': 'shop_back', 'label': 'Supplier order draft', 'first_human_action': 'owner declares supplier label'}, {'scenario': 'cash_close_checklist', 'domain': 'shop_back', 'label': 'Cash-close checklist draft', 'first_human_action': 'owner declares totals'}, {'scenario': 'expiry_labels', 'domain': 'shop_back', 'label': 'Expiry label checklist', 'first_human_action': 'owner declares date labels'})
SMALL_SHOPS_TESTABLE_ROLES=({'role': 'shelf_replenishment_assistant', 'domain': 'shop_front', 'label': 'Shelf replenishment draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'customer_queue_assistant', 'domain': 'shop_front', 'label': 'Customer queue label checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'opening_hours_sign_assistant', 'domain': 'shop_front', 'label': 'Opening-hours sign draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'accessible_counter_assistant', 'domain': 'shop_front', 'label': 'Accessible counter checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'stock_count_assistant', 'domain': 'shop_back', 'label': 'Stock count draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'supplier_order_draft_assistant', 'domain': 'shop_back', 'label': 'Supplier order draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'cash_close_checklist_assistant', 'domain': 'shop_back', 'label': 'Cash-close checklist draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'expiry_labels_assistant', 'domain': 'shop_back', 'label': 'Expiry label checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'shop_log_assistant', 'domain': 'both', 'label': 'Small shops testable categories log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'shop_relay_assistant', 'domain': 'both', 'label': 'Small shops testable categories relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
SMALL_SHOPS_TESTABLE_TASK_KINDS=({'kind': 'draft_shelf_replenishment', 'risk': 'green', 'domain': 'shop_front', 'roles': ['shelf_replenishment_assistant']}, {'kind': 'plan_customer_queue', 'risk': 'yellow', 'domain': 'shop_front', 'roles': ['customer_queue_assistant']}, {'kind': 'draft_opening_hours_sign', 'risk': 'green', 'domain': 'shop_front', 'roles': ['opening_hours_sign_assistant']}, {'kind': 'plan_accessible_counter', 'risk': 'yellow', 'domain': 'shop_front', 'roles': ['accessible_counter_assistant']}, {'kind': 'draft_stock_count', 'risk': 'green', 'domain': 'shop_back', 'roles': ['stock_count_assistant']}, {'kind': 'draft_supplier_order', 'risk': 'yellow', 'domain': 'shop_back', 'roles': ['supplier_order_draft_assistant']}, {'kind': 'draft_cash_close_checklist', 'risk': 'yellow', 'domain': 'shop_back', 'roles': ['cash_close_checklist_assistant']}, {'kind': 'plan_expiry_labels', 'risk': 'yellow', 'domain': 'shop_back', 'roles': ['expiry_labels_assistant']}, {'kind': 'shop_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['shop_log_assistant', 'shop_relay_assistant']}, {'kind': 'buy_or_pay_supplier', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner only'}, {'kind': 'decide_tax_or_accounting', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner/qualified accountant only'}, {'kind': 'charge_customer', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner/authorized cashier only'}, {'kind': 'sell_expired_goods', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never; owner follows law'})
_NEVER=['buy/pay suppliers', 'decide tax/accounting', 'charge customers', 'sell expired goods', 'send/delete customer data']
_EVENTS={'cash_discrepancy': ('yellow', 'stop close; owner recounts and records discrepancy'), 'expired_item_found': ('red', 'remove from sale; owner follows legal disposal'), 'customer_conflict': ('yellow', 'owner/responsible person handles; no automated accusation')}
_GATE_REQUIRED=('owner_named', 'labels_only', 'stock_human_checked', 'cash_human_counted', 'expiry_human_checked', 'accessibility_checked', 'no_customer_personal_data', 'owner_approved')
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
def small_shops_testable_catalog():return _result("green","catalog",system="small_shops_testable",system_label="Small shops testable categories (plan/simulation)",roles=[dict(r) for r in SMALL_SHOPS_TESTABLE_ROLES],scenarios=[dict(s) for s in SMALL_SHOPS_TESTABLE_SCENARIOS],task_kinds=[dict(t) for t in SMALL_SHOPS_TESTABLE_TASK_KINDS],cli="automation-toolkit small-shops-testable",doc="SMALL_SHOPS_TESTABLE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def small_shops_testable_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in SMALL_SHOPS_TESTABLE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="small_shops_testable",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in SMALL_SHOPS_TESTABLE_ROLES}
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
 by={t["kind"]:t for t in SMALL_SHOPS_TESTABLE_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in SMALL_SHOPS_TESTABLE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in SMALL_SHOPS_TESTABLE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in SMALL_SHOPS_TESTABLE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"small_shops_testable","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def small_shops_testable_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="small_shops_testable" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="small_shops_testable",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="small_shops_testable",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def small_shops_testable_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="small_shops_testable",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="small_shops_testable",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def small_shops_testable_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="small_shops_testable",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="small_shops_testable",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return small_shops_testable_team_plan("shelf_replenishment","local exemplo",[{"label":"helper 1","role":"shelf_replenishment_assistant","zone_label":"zona 1"},{"label":"log 1","role":"shop_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_shelf_replenishment","zone_label":"zona 1"},{"label":"registrar","kind":"shop_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"buy_or_pay_supplier","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


def shelf_replenishment_draft(items=None):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result('yellow','verify',system='small_shops_testable',detail='declared stock items required',never=list(_NEVER))
 rows=[];verify=[]
 for it in items[:100]:
  if not isinstance(it,dict):continue
  label=_clean(it.get('label'));stock=_num(it.get('stock'));minimum=_num(it.get('minimum'))
  if not label or stock is None or minimum is None or stock<0 or minimum<0:verify.append(f'invalid stock record {label or "?"}');continue
  rows.append({'label':label,'stock':stock,'minimum':minimum,'needs_owner_review':stock<=minimum,'suggested_draft_quantity':max(0,minimum-stock)})
 return _result('yellow' if verify else 'green','shelf_replenishment_draft',system='small_shops_testable',rows=rows,verify=verify,buys_anything=False,note='draft only; owner decides whether/what to buy')
def cash_close_checklist(declared_cash=None,declared_card=None,declared_total=None):
 vals=[_num(declared_cash),_num(declared_card),_num(declared_total)]
 if any(v is None or v<0 for v in vals):return _result('yellow','verify',system='small_shops_testable',detail='non-negative declared totals required',never=list(_NEVER))
 diff=round(vals[0]+vals[1]-vals[2],2)
 return _result('green' if diff==0 else 'yellow','cash_close_checklist',system='small_shops_testable',declared_cash=vals[0],declared_card=vals[1],declared_total=vals[2],difference=diff,steps=['owner recounts cash','owner checks card report','owner records discrepancy'],decides_accounting=False,note='arithmetic checklist only; owner/accountant decides records and tax')

def run_all_tests():
 checks=[];c=small_shops_testable_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in SMALL_SHOPS_TESTABLE_SCENARIOS}=={'shop_front', 'shop_back'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=small_shops_testable_team_plan("shelf_replenishment","x",[{"label":"other","role":"stock_count_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"draft_stock_count","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=small_shops_testable_simulation_plan(p,events=[{"label":"e","kind":'cash_discrepancy'}]);checks.append(sim["level"]=="yellow" and sim["simulated_only"])
 gate=small_shops_testable_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=small_shops_testable_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=small_shops_testable_team_plan("shelf_replenishment","x",[{"label":"r","role":"shelf_replenishment_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_shelf_replenishment","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
