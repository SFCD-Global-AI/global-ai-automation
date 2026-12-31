"""Pets care assistant (plan / simulation only).

Owner queue increment 45: daily care reminders and vet-visit preparation kept strictly apart; named owner and veterinarian decide health. Domains daily_care and vet_preparation
kept strictly apart. Plan/checklist/draft only; a named
responsible person is always in charge. Never: diagnose/treat pet; administer medication; decide food/dose; punish/restrain pet; leave pet in hot car; breed/sell pet.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1734.0"
__all__=["PETS_CARE_ROLES","PETS_CARE_SCENARIOS","PETS_CARE_TASK_KINDS","pets_care_catalog","pets_care_team_plan","pets_care_simulation_plan","pets_care_safety_gate_plan","pets_care_draft_plan","run_all_tests"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
PETS_CARE_SCENARIOS=({'scenario': 'feeding_routine_reminder', 'domain': 'daily_care', 'label': 'Feeding routine reminder (owner amounts)', 'first_human_action': 'owner confirms food/amounts from vet guidance'}, {'scenario': 'walk_routine_plan', 'domain': 'daily_care', 'label': 'Walk routine plan (mapped route labels)', 'first_human_action': 'owner confirms route, leash and weather'}, {'scenario': 'play_enrichment_plan', 'domain': 'daily_care', 'label': 'Play/enrichment plan', 'first_human_action': 'owner confirms safe toys labels'}, {'scenario': 'grooming_reminder', 'domain': 'daily_care', 'label': 'Grooming reminder (gentle, stop if stressed)', 'first_human_action': 'owner confirms grooming needs'}, {'scenario': 'vet_visit_preparation', 'domain': 'vet_preparation', 'label': 'Vet visit preparation checklist', 'first_human_action': 'owner confirms appointment label'}, {'scenario': 'vaccination_reminder', 'domain': 'vet_preparation', 'label': 'Vaccination reminder (official record)', 'first_human_action': 'owner confirms record with veterinarian'}, {'scenario': 'symptom_observation_log', 'domain': 'vet_preparation', 'label': 'Symptom observation log (labels for vet)', 'first_human_action': 'owner records only what was seen'}, {'scenario': 'travel_pet_checklist', 'domain': 'vet_preparation', 'label': 'Travel with pet checklist', 'first_human_action': 'owner confirms carrier/documents labels'})
PETS_CARE_ROLES=({'role': 'feeding_reminder', 'domain': 'daily_care', 'label': 'Feeding reminder assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'walk_planner', 'domain': 'daily_care', 'label': 'Walk planner assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'play_planner', 'domain': 'daily_care', 'label': 'Play planner assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'grooming_reminder', 'domain': 'daily_care', 'label': 'Grooming reminder assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'vet_visit_assistant', 'domain': 'vet_preparation', 'label': 'Vet visit preparation assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'vaccine_reminder', 'domain': 'vet_preparation', 'label': 'Vaccination reminder assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'observation_log_assistant', 'domain': 'vet_preparation', 'label': 'Observation log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'travel_checklist_assistant', 'domain': 'vet_preparation', 'label': 'Travel checklist assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'pet_log_assistant', 'domain': 'both', 'label': 'Pet log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'pet_relay_assistant', 'domain': 'both', 'label': 'Pet relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
PETS_CARE_TASK_KINDS=({'kind': 'remind_feeding', 'risk': 'green', 'domain': 'daily_care', 'roles': ['feeding_reminder']}, {'kind': 'plan_walk', 'risk': 'yellow', 'domain': 'daily_care', 'roles': ['walk_planner']}, {'kind': 'plan_play', 'risk': 'green', 'domain': 'daily_care', 'roles': ['play_planner']}, {'kind': 'remind_grooming', 'risk': 'green', 'domain': 'daily_care', 'roles': ['grooming_reminder']}, {'kind': 'prepare_vet_visit', 'risk': 'yellow', 'domain': 'vet_preparation', 'roles': ['vet_visit_assistant']}, {'kind': 'remind_vaccination', 'risk': 'yellow', 'domain': 'vet_preparation', 'roles': ['vaccine_reminder']}, {'kind': 'log_observation', 'risk': 'yellow', 'domain': 'vet_preparation', 'roles': ['observation_log_assistant']}, {'kind': 'draft_travel_checklist', 'risk': 'yellow', 'domain': 'vet_preparation', 'roles': ['travel_checklist_assistant']}, {'kind': 'pet_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['pet_log_assistant', 'pet_relay_assistant']}, {'kind': 'diagnose_pet', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'named veterinarian'}, {'kind': 'administer_medication', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner per veterinarian prescription only'}, {'kind': 'decide_food_or_dose', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'named veterinarian'}, {'kind': 'surgery_or_treatment', 'risk': 'red', 'domain': 'vet_preparation', 'roles': [], 'professional': 'named veterinarian'}, {'kind': 'punish_or_restrain_pet', 'risk': 'red', 'domain': 'daily_care', 'roles': [], 'professional': 'never punish; qualified trainer/vet for behaviour'}, {'kind': 'leave_pet_in_hot_car', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never; owner responsibility'}, {'kind': 'breed_or_sell_pet', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'owner + local law; nothing sold here'})
_NEVER=['diagnose/treat pet', 'administer medication', 'decide food/dose', 'punish/restrain pet', 'leave pet in hot car', 'breed/sell pet', 'mix daily care and vet preparation domains', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'pet_injured_or_bleeding': ('red', 'call veterinarian/emergency vet now'), 'pet_not_eating_or_vomiting': ('red', 'call veterinarian today'), 'pet_aggressive_or_fearful': ('red', 'stop, give space, qualified professional'), 'heat_stress_signs': ('red', 'shade/water, call veterinarian now'), 'lost_pet': ('yellow', 'owner search + official/local channels'), 'tick_or_parasite_seen': ('yellow', 'flag for veterinarian guidance')}
_GATE_REQUIRED=('owner_named_and_approved', 'veterinarian_named', 'feeding_amounts_from_vet', 'vaccination_record_checked', 'safe_route_and_leash', 'carrier_and_documents_labels', 'emergency_vet_contact_label', 'consent_of_household', 'local_law_checked', 'privacy_review')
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
def pets_care_catalog():return _result("green","catalog",system="pets_care",system_label="Pets care assistant (plan/simulation)",roles=[dict(r) for r in PETS_CARE_ROLES],scenarios=[dict(s) for s in PETS_CARE_SCENARIOS],task_kinds=[dict(t) for t in PETS_CARE_TASK_KINDS],cli="automation-toolkit pets-care",doc="PETS_CARE.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def pets_care_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in PETS_CARE_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="pets_care",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in PETS_CARE_ROLES}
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
 by={t["kind"]:t for t in PETS_CARE_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in PETS_CARE_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in PETS_CARE_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in PETS_CARE_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"pets_care","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def pets_care_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="pets_care" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="pets_care",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="pets_care",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def pets_care_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="pets_care",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="pets_care",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def pets_care_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="pets_care",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="pets_care",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return pets_care_team_plan("feeding_routine_reminder","casa exemplo",[{"label":"helper 1","role":"feeding_reminder","zone_label":"zona 1"},{"label":"log 1","role":"pet_log_assistant","zone_label":"base"}],[{"label":"lembrar racao","kind":"remind_feeding","zone_label":"zona 1"},{"label":"registrar pet","kind":"pet_count_log","zone_label":"base","depends_on":["lembrar racao"]},{"label":"diagnosticar pet","kind":"diagnose_pet","zone_label":"zona 1","depends_on":["lembrar racao"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)
def run_all_tests():
 checks=[];c=pets_care_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in PETS_CARE_SCENARIOS}=={"daily_care","vet_preparation"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=pets_care_team_plan("feeding_routine_reminder","x",[{"label":"other","role":"vet_visit_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"prepare_vet_visit","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=pets_care_simulation_plan(p,events=[{"label":"e","kind":"pet_injured_or_bleeding"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=pets_care_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=pets_care_draft_plan([{"material_label":"racao rotulada","quantity":2,"unit_label":"pacotes","zone_label":"despensa","destination_label":"rotina aprovada","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["pacotes"]==2)
 refused=pets_care_team_plan("feeding_routine_reminder","x",[{"label":"r","role":"feeding_reminder","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"remind_feeding","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
