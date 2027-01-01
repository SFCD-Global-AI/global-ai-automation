"""Sign-language interpreter packets by country (plan/simulation).

Grand queue increment 192: domains interpreter_packets and packet_admin kept strictly apart. Larger-quantity/higher-quality standard (QUALITY_STANDARD.md): 12 scenarios, 14 roles, edge cases, rollback, accessibility/language/evidence labels, 25 tests. Plan/checklist/draft only; a named responsible person is always in charge. Never: interpret sign language unqualified, claim native reviewed without review, auto publish packet, publish personal data, buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1881.0"
__all__=['SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_ROLES','SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_SCENARIOS','SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_TASK_KINDS','sign_language_interpreter_packets_country_catalog','sign_language_interpreter_packets_country_team_plan','sign_language_interpreter_packets_country_simulation_plan','sign_language_interpreter_packets_country_safety_gate_plan','sign_language_interpreter_packets_country_draft_plan','run_all_tests','build_sign_language_interpreter_packets_country','validate_sign_language_interpreter_packets_country']
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_SCENARIOS=[{'scenario': 'interpreter_request_labels', 'domain': 'interpreter_packets', 'label': 'Interpreter Request Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'country_labels', 'domain': 'interpreter_packets', 'label': 'Country Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'appointment_labels', 'domain': 'interpreter_packets', 'label': 'Appointment Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'consent_labels', 'domain': 'interpreter_packets', 'label': 'Consent Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'accessibility_labels', 'domain': 'interpreter_packets', 'label': 'Accessibility Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'emergency_labels', 'domain': 'interpreter_packets', 'label': 'Emergency Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'review_packet_labels', 'domain': 'packet_admin', 'label': 'Review Packet Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'credential_labels', 'domain': 'packet_admin', 'label': 'Credential Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'privacy_labels', 'domain': 'packet_admin', 'label': 'Privacy Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'schedule_labels', 'domain': 'packet_admin', 'label': 'Schedule Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'feedback_labels', 'domain': 'packet_admin', 'label': 'Feedback Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}, {'scenario': 'archive_labels', 'domain': 'packet_admin', 'label': 'Archive Labels', 'first_human_action': 'responsible person declares labels and consent', 'edge_cases': ['missing or duplicate labels', 'person distressed', 'official guidance changed'], 'emergency_labels': ['plain language', 'large print', 'captions/audio description labels'], 'accessibility_labels': ['essential phrases only unless native-reviewed'], 'evidence_labels': ['experimental', 'no real-world proof claimed'], 'rollback': ['discard draft', 'restore previous labels']}]
SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_ROLES=[{'role': 'interpreter_request_labels_assistant', 'domain': 'interpreter_packets', 'label': 'Interpreter Request Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'country_labels_assistant', 'domain': 'interpreter_packets', 'label': 'Country Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'appointment_labels_assistant', 'domain': 'interpreter_packets', 'label': 'Appointment Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'consent_labels_assistant', 'domain': 'interpreter_packets', 'label': 'Consent Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'accessibility_labels_assistant', 'domain': 'interpreter_packets', 'label': 'Accessibility Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'emergency_labels_assistant', 'domain': 'interpreter_packets', 'label': 'Emergency Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'review_packet_labels_assistant', 'domain': 'packet_admin', 'label': 'Review Packet Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'credential_labels_assistant', 'domain': 'packet_admin', 'label': 'Credential Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'privacy_labels_assistant', 'domain': 'packet_admin', 'label': 'Privacy Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'schedule_labels_assistant', 'domain': 'packet_admin', 'label': 'Schedule Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'feedback_labels_assistant', 'domain': 'packet_admin', 'label': 'Feedback Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'archive_labels_assistant', 'domain': 'packet_admin', 'label': 'Archive Labels assistant', 'does': ['planned checklist sequence', 'label log', 'edge-case check'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'sign_language_interpreter_packets_country_log_assistant', 'domain': 'both', 'label': 'Sign-language interpreter packets by country (plan/simulation) log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'sign_language_interpreter_packets_country_relay_assistant', 'domain': 'both', 'label': 'Sign-language interpreter packets by country (plan/simulation) relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}]
SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_TASK_KINDS=[{'kind': 'label_interpreter_request_labels', 'risk': 'yellow', 'domain': 'interpreter_packets', 'roles': ['interpreter_request_labels_assistant']}, {'kind': 'label_country_labels', 'risk': 'yellow', 'domain': 'interpreter_packets', 'roles': ['country_labels_assistant']}, {'kind': 'label_appointment_labels', 'risk': 'yellow', 'domain': 'interpreter_packets', 'roles': ['appointment_labels_assistant']}, {'kind': 'label_consent_labels', 'risk': 'yellow', 'domain': 'interpreter_packets', 'roles': ['consent_labels_assistant']}, {'kind': 'label_accessibility_labels', 'risk': 'yellow', 'domain': 'interpreter_packets', 'roles': ['accessibility_labels_assistant']}, {'kind': 'label_emergency_labels', 'risk': 'yellow', 'domain': 'interpreter_packets', 'roles': ['emergency_labels_assistant']}, {'kind': 'label_review_packet_labels', 'risk': 'yellow', 'domain': 'packet_admin', 'roles': ['review_packet_labels_assistant']}, {'kind': 'label_credential_labels', 'risk': 'yellow', 'domain': 'packet_admin', 'roles': ['credential_labels_assistant']}, {'kind': 'label_privacy_labels', 'risk': 'yellow', 'domain': 'packet_admin', 'roles': ['privacy_labels_assistant']}, {'kind': 'label_schedule_labels', 'risk': 'yellow', 'domain': 'packet_admin', 'roles': ['schedule_labels_assistant']}, {'kind': 'label_feedback_labels', 'risk': 'yellow', 'domain': 'packet_admin', 'roles': ['feedback_labels_assistant']}, {'kind': 'label_archive_labels', 'risk': 'yellow', 'domain': 'packet_admin', 'roles': ['archive_labels_assistant']}, {'kind': 'sign_language_interpreter_packets_country_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['sign_language_interpreter_packets_country_log_assistant', 'sign_language_interpreter_packets_country_relay_assistant']}, {'kind': 'interpret_sign_language_unqualified', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'qualified interpreter only'}, {'kind': 'claim_native_reviewed_without_review', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never'}, {'kind': 'auto_publish_packet', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never'}, {'kind': 'publish_personal_data', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never'}]
_NEVER=['interpret sign language unqualified', 'claim native reviewed without review', 'auto publish packet', 'publish personal data', 'buy/sell/pay/send/delete']
_EVENTS={'interpreter_mismatch_reported': ('red','stop; responsible professional decides'),'person_distressed':('yellow','pause; named lead decides'),'official_guidance_changed':('yellow','verify official guidance'),'consent_withdrawn':('yellow','pause; remove labels, human decides')}
_GATE_REQUIRED=('sign_language_interpreter_packets_country_lead_named','consent_checked','dignity_checked','official_guidance_checked','no_tracking_checked','safeguarding_lead_named','emergency_contacts_declared','owner_approved')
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
def sign_language_interpreter_packets_country_catalog():return _result("green","catalog",system="sign_language_interpreter_packets_country",system_label="Sign-language interpreter packets by country (plan/simulation)",roles=[dict(r) for r in SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_ROLES],scenarios=[dict(s) for s in SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_SCENARIOS],task_kinds=[dict(t) for t in SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_TASK_KINDS],cli="automation-toolkit sign-language-interpreter-packets-country",doc="SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY.md",never=list(_NEVER),quality_profile={"scenarios":12,"roles":14,"tests":25,"edge_cases":True,"rollback":True,"emergency_labels":True,"accessibility_labels":True,"evidence_labels":True,"standard":"QUALITY_STANDARD.md"},note="plan only; named responsible person decides; nothing real has run this")
def sign_language_interpreter_packets_country_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="sign_language_interpreter_packets_country",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_ROLES}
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
 by={t["kind"]:t for t in SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"sign_language_interpreter_packets_country","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def sign_language_interpreter_packets_country_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="sign_language_interpreter_packets_country" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="sign_language_interpreter_packets_country",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="sign_language_interpreter_packets_country",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def sign_language_interpreter_packets_country_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="sign_language_interpreter_packets_country",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="sign_language_interpreter_packets_country",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def sign_language_interpreter_packets_country_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="sign_language_interpreter_packets_country",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="sign_language_interpreter_packets_country",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return sign_language_interpreter_packets_country_team_plan("interpreter_request_labels","local exemplo",[{"label":"helper 1","role":"interpreter_request_labels_assistant","zone_label":"zona 1"},{"label":"log 1","role":"sign_language_interpreter_packets_country_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"label_interpreter_request_labels","zone_label":"zona 1"},{"label":"registrar","kind":"sign_language_interpreter_packets_country_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"interpret_sign_language_unqualified","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)


_DEEP_FIELDS=('title','preconditions','steps','approval_stop','edge_cases','rollback','tests','emergency_labels','accessibility_labels','evidence_labels','risks','verification')
def build_sign_language_interpreter_packets_country(recipes=None):
 r=_guard(recipes)
 if r:return r
 if not isinstance(recipes,list) or not recipes:return _result('yellow','verify',system='sign_language_interpreter_packets_country',detail='recipe label records required',never=list(_NEVER))
 rows=[]
 for rec in recipes[:50]:
  if not isinstance(rec,dict):continue
  title=_clean(rec.get('title')) or 'untitled recipe'
  rows.append({'title':title,'preconditions':['named responsible person','consent where people are involved','official source where rules matter'],'steps':['read declared labels','draft plan/checklist','stop at approval point','human decides'],'approval_stop':'before spend/send/delete/move or red task','edge_cases':['missing/duplicate labels','person distressed','official guidance changed','dangerous request refused'],'rollback':['discard draft','restore previous labels','record what changed'],'tests':['catalog','domain separation','red task unassigned','secret/dangerous refusal','simulation event'],'emergency_labels':['plain language','large-print draft','captions/audio-description labels'],'accessibility_labels':['essential phrases only unless native-reviewed'],'evidence_labels':['experimental','no real-world proof claimed'],'risks':['red task stays professional/owner-only','consent can be withdrawn'],'verification':['run targeted tests','human reviews draft before any real use']})
 return _result('green','sign_language_interpreter_packets_country_draft',system='sign_language_interpreter_packets_country',recipes=rows,auto_publishes=False,executes=False,note='deep draft only; maintainer reviews, tests and decides publication')
def validate_sign_language_interpreter_packets_country(pack=None):
 recipes=pack.get('recipes') if isinstance(pack,dict) else None
 r=_guard([x.get('title') for x in recipes if isinstance(x,dict)] if isinstance(recipes,list) else None)
 if r:return r
 if not isinstance(recipes,list) or not recipes:return _result('yellow','verify',system='sign_language_interpreter_packets_country',detail='pack with recipes required',never=list(_NEVER))
 rows=[]
 for rec in recipes[:50]:
  if not isinstance(rec,dict):continue
  missing=[f for f in _DEEP_FIELDS if not rec.get(f)]
  rows.append({'title':_clean(rec.get('title')) or 'untitled','missing':missing,'complete':not missing})
 complete=all(x['complete'] for x in rows) and bool(rows)
 return _result('green' if complete else 'yellow','sign_language_interpreter_packets_country_validation',system='sign_language_interpreter_packets_country',recipes=rows,complete=complete,certifies=False,note='structure validation only; not safety certification or real-world proof')

def run_all_tests():
 checks=[];c=sign_language_interpreter_packets_country_catalog();checks.append(c["level"]=="green" and len(c["roles"])==14 and len(c["scenarios"])==12 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in SIGN_LANGUAGE_INTERPRETER_PACKETS_COUNTRY_SCENARIOS}=={'interpreter_packets','packet_admin'})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=sign_language_interpreter_packets_country_team_plan("interpreter_request_labels","x",[{"label":"other","role":"review_packet_labels_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"label_review_packet_labels","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=sign_language_interpreter_packets_country_simulation_plan(p,events=[{"label":"e","kind":'interpreter_mismatch_reported'}]);checks.append(sim["level"]=='red' and sim["simulated_only"])
 gate=sign_language_interpreter_packets_country_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=sign_language_interpreter_packets_country_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=sign_language_interpreter_packets_country_team_plan("interpreter_request_labels","x",[{"label":"r","role":"interpreter_request_labels_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"label_interpreter_request_labels","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
