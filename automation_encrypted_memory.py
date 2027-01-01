"""Optional encrypted memory (opt-in) (plan / simulation only).

Owner queue increment 60: Opt-in only: scrypt + ChaCha20 + HMAC-SHA256 note envelope returned to owner, nothing stored/uploaded by the toolkit, passphrase never stored, tamper/wrong passphrase refused. Domains vault and consent kept strictly apart. Plan/checklist/draft only; a named responsible person is always in charge. Never: store without consent; share passphrase; recover lost passphrase; collect sensitive data; delete without owner; upload to cloud; record/track people; buy/sell/pay/send/delete.
No real device/robot has run this; experimental.
"""
from __future__ import annotations
import hashlib,json,math,re
import automation_decision as _decision
__version__="3.1749.0"
__all__=["ENCRYPTED_MEMORY_ROLES","ENCRYPTED_MEMORY_SCENARIOS","ENCRYPTED_MEMORY_TASK_KINDS","encrypted_memory_catalog","encrypted_memory_team_plan","encrypted_memory_simulation_plan","encrypted_memory_safety_gate_plan","encrypted_memory_draft_plan","run_all_tests","encrypt_memory_note","decrypt_memory_note"]
_BASE={"executes":False,"sends":False,"spends":False,"deletes":False,"moves_robot":False,"tracks_people":False,"records_people":False,"execution_allowed":False,"mode":"plan_simulation_only","experimental":True,"network_opened":False,"connected":False,"commands_real_robot":False}
_SECRET_RE=re.compile(r"(api[_-]?key|access[_-]?token|password|passwd|secret|private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})",re.I)
ENCRYPTED_MEMORY_SCENARIOS=({'scenario': 'optin_setup_checklist', 'domain': 'vault', 'label': 'Opt-in setup checklist', 'first_human_action': 'owner explicitly opts in'}, {'scenario': 'retention_labels', 'domain': 'vault', 'label': 'Retention labels review', 'first_human_action': 'owner declares retention labels'}, {'scenario': 'export_draft', 'domain': 'vault', 'label': 'Export draft checklist', 'first_human_action': 'owner approves export draft'}, {'scenario': 'deletion_request_plan', 'domain': 'vault', 'label': 'Deletion request plan', 'first_human_action': 'owner confirms deletion request'}, {'scenario': 'encrypt_note', 'domain': 'consent', 'label': 'Encrypt note envelope', 'first_human_action': 'owner supplies passphrase transiently'}, {'scenario': 'decrypt_note', 'domain': 'consent', 'label': 'Decrypt note envelope', 'first_human_action': 'owner consents and supplies passphrase'}, {'scenario': 'passphrase_rotation_plan', 'domain': 'consent', 'label': 'Passphrase rotation plan', 'first_human_action': 'owner approves rotation plan'}, {'scenario': 'integrity_check', 'domain': 'consent', 'label': 'Integrity check', 'first_human_action': 'owner verifies envelope integrity'})
ENCRYPTED_MEMORY_ROLES=({'role': 'optin_setup_assistant', 'domain': 'vault', 'label': 'Opt-in setup assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'retention_label_assistant', 'domain': 'vault', 'label': 'Retention label assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'export_draft_assistant', 'domain': 'vault', 'label': 'Export draft assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'deletion_plan_assistant', 'domain': 'vault', 'label': 'Deletion plan assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'encrypt_note_assistant', 'domain': 'consent', 'label': 'Encrypt note assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'decrypt_note_assistant', 'domain': 'consent', 'label': 'Decrypt note assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'rotation_plan_assistant', 'domain': 'consent', 'label': 'Rotation plan assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'integrity_check_assistant', 'domain': 'consent', 'label': 'Integrity check assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'memory_log_assistant', 'domain': 'both', 'label': 'Memory log assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10}, {'role': 'memory_relay_assistant', 'domain': 'both', 'label': 'Memory relay assistant', 'does': ['planned checklist sequence', 'label log'], 'human_does': ['named responsible person decides'], 'zone': 'mapped zone', 'planning_speed_kmh': 2, 'planning_payload_kg': 10})
ENCRYPTED_MEMORY_TASK_KINDS=({'kind': 'draft_optin_setup', 'risk': 'yellow', 'domain': 'vault', 'roles': ['optin_setup_assistant']}, {'kind': 'review_retention_labels', 'risk': 'yellow', 'domain': 'vault', 'roles': ['retention_label_assistant']}, {'kind': 'draft_memory_export', 'risk': 'yellow', 'domain': 'vault', 'roles': ['export_draft_assistant']}, {'kind': 'plan_deletion_request', 'risk': 'yellow', 'domain': 'vault', 'roles': ['deletion_plan_assistant']}, {'kind': 'encrypt_memory_note_task', 'risk': 'yellow', 'domain': 'consent', 'roles': ['encrypt_note_assistant']}, {'kind': 'decrypt_memory_note_task', 'risk': 'yellow', 'domain': 'consent', 'roles': ['decrypt_note_assistant']}, {'kind': 'plan_passphrase_rotation', 'risk': 'yellow', 'domain': 'consent', 'roles': ['rotation_plan_assistant']}, {'kind': 'check_envelope_integrity', 'risk': 'yellow', 'domain': 'consent', 'roles': ['integrity_check_assistant']}, {'kind': 'memory_count_log', 'risk': 'green', 'domain': 'both', 'roles': ['memory_log_assistant', 'memory_relay_assistant']}, {'kind': 'store_without_consent', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'never store without explicit opt-in'}, {'kind': 'share_passphrase', 'risk': 'red', 'domain': 'consent', 'roles': [], 'professional': 'never share passphrase'}, {'kind': 'recover_lost_passphrase', 'risk': 'red', 'domain': 'consent', 'roles': [], 'professional': 'cannot recover; owner keeps passphrase safe'}, {'kind': 'collect_sensitive_data', 'risk': 'red', 'domain': 'vault', 'roles': [], 'professional': 'owner decides; labels only here'}, {'kind': 'delete_without_owner', 'risk': 'red', 'domain': 'vault', 'roles': [], 'professional': 'owner confirmation only'}, {'kind': 'upload_to_cloud', 'risk': 'red', 'domain': 'both', 'roles': [], 'professional': 'separate owner decision; nothing uploaded here'})
_NEVER=['store without consent', 'share passphrase', 'recover lost passphrase', 'collect sensitive data', 'delete without owner', 'upload to cloud', 'record/track people', 'buy/sell/pay/send/delete']
_EVENTS={'integrity_check_failed': ('red', 'stop; wrong passphrase or tampered envelope'), 'consent_withdrawn': ('yellow', 'stop and owner decides deletion/export'), 'weak_passphrase': ('yellow', 'choose stronger passphrase; never stored'), 'envelope_malformed': ('yellow', 'owner checks envelope source'), 'storage_location_unknown': ('yellow', 'owner decides where envelope is kept')}
_GATE_REQUIRED=('explicit_opt_in', 'owner_named_and_approved', 'passphrase_never_stored', 'retention_labels_declared', 'deletion_plan_checked', 'export_reviewed_by_owner', 'integrity_mac_checked', 'privacy_review', 'offline_only', 'local_law_checked')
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
def encrypted_memory_catalog():return _result("green","catalog",system="encrypted_memory",system_label="Optional encrypted memory (opt-in) (plan/simulation)",roles=[dict(r) for r in ENCRYPTED_MEMORY_ROLES],scenarios=[dict(s) for s in ENCRYPTED_MEMORY_SCENARIOS],task_kinds=[dict(t) for t in ENCRYPTED_MEMORY_TASK_KINDS],cli="automation-toolkit encrypted-memory",doc="ENCRYPTED_MEMORY.md",never=list(_NEVER),note="plan only; named responsible person decides; nothing real has run this")
def encrypted_memory_team_plan(scenario,area_label,robots,tasks,responsible_professional_role="",owner_approved=False):
 r=_guard(scenario,area_label,robots,tasks,responsible_professional_role)
 if r:return r
 scenario,area,prof=_clean(scenario),_clean(area_label),_clean(responsible_professional_role);names={s["scenario"] for s in ENCRYPTED_MEMORY_SCENARIOS}
 if scenario not in names or not area or not isinstance(robots,list) or not isinstance(tasks,list) or not robots or not tasks:return _result("yellow","verify",system="encrypted_memory",detail="known scenario, area, helper, task required",scenarios=sorted(names),never=list(_NEVER))
 verify=[];team=[];seen=set();role_names={x["role"] for x in ENCRYPTED_MEMORY_ROLES}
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
 by={t["kind"]:t for t in ENCRYPTED_MEMORY_TASK_KINDS};rows=[];st=set()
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
 domain=next(s["domain"] for s in ENCRYPTED_MEMORY_SCENARIOS if s["scenario"]==scenario);rd={x["role"]:x["domain"] for x in ENCRYPTED_MEMORY_ROLES}
 for m in team:
  if rd.get(m["role"]) not in (None,"both",domain):verify.append(f"helper {m['label']} {rd[m['role']]} in {domain}; domains stay strictly apart")
 for t in rows:
  spec=by.get(t["kind"])
  if spec and spec["domain"] not in ("both",domain):verify.append(f"task {t['label']} {spec['domain']} in {domain}; domains stay strictly apart")
 if not prof:verify.append("named responsible person required")
 if not owner_approved:verify.append("owner has not approved")
 first=next(s["first_human_action"] for s in ENCRYPTED_MEMORY_SCENARIOS if s["scenario"]==scenario);level="yellow" if verify else "green"
 plan={"system":"encrypted_memory","scenario":scenario,"area_label":area,"responsible_professional_role":prof,"first_human_action":first,"team":team,"tasks":rows,"order":order,"zone_conflicts":conf,"professional_tasks":prof_tasks}
 return _result(level,"team_plan_draft" if level=="green" else "verify",**plan,verify=verify,never=list(_NEVER),plan_hash=_hash(plan),note="draft only; named responsible person owns decisions and red tasks")
def encrypted_memory_simulation_plan(team_plan,events=None):
 r=_guard(events)
 if r:return r
 if not isinstance(team_plan,dict) or team_plan.get("system")!="encrypted_memory" or not isinstance(team_plan.get("tasks"),list):return _result("yellow","verify",system="encrypted_memory",detail="team plan required",never=list(_NEVER))
 steps=[]
 for label in team_plan.get("order") or []:
  t=next((x for x in team_plan["tasks"] if x.get("label")==label),None)
  if t:steps.append({"task":label,"simulated":"handed_to_professional" if t.get("risk")=="red" else "helper_plans_under_responsible_person" if t.get("assigned_to") else "waiting_no_helper","level":"red" if t.get("risk")=="red" else "yellow","assigned_to":t.get("assigned_to") if t.get("risk")!="red" else None})
 er=[]
 for e in events or []:
  kind=(_clean(e.get("kind")) if isinstance(e,dict) else "") or "unknown";level,resp=_EVENTS.get(kind,("yellow","verify with responsible person"));er.append({"label":_clean(e.get("label")) if isinstance(e,dict) else "","kind":kind,"level":level,"response":resp})
 return _result("red" if any(x["level"]=="red" for x in er) else "yellow","team_simulation",system="encrypted_memory",steps=steps,events=er,simulated_only=True,never=list(_NEVER),note="simulation only; nothing executed")
def encrypted_memory_safety_gate_plan(checks,responsible_professional_role="",official_sources=None):
 r=_guard(checks,responsible_professional_role,official_sources)
 if r:return r
 if not isinstance(checks,dict):return _result("yellow","verify",system="encrypted_memory",detail="checks required",required=list(_GATE_REQUIRED),never=list(_NEVER))
 verify=[];rows=[]
 for n in _GATE_REQUIRED:
  ok=checks.get(n) is True;rows.append({"check":n,"ok":ok})
  if not ok:verify.append(f"missing: {n}")
 official=[s for s in [_clean(x) for x in official_sources or [] if isinstance(x,str)] if s.lower().startswith("official:")]
 if not official:verify.append("official source required")
 if not _clean(responsible_professional_role):verify.append("named responsible person required")
 level="yellow" if verify else "green";return _result(level,"ready_for_supervised_pilot_decision" if level=="green" else "verify",system="encrypted_memory",checks=rows,verify=verify,official_sources=official,responsible_professional_role=_clean(responsible_professional_role),never=list(_NEVER),note="gate authorizes no red task")
def encrypted_memory_draft_plan(items,owner_approved=False):
 r=_guard(items)
 if r:return r
 if not isinstance(items,list) or not items:return _result("yellow","verify",system="encrypted_memory",detail="item required",never=list(_NEVER))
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
 level="yellow" if verify else "green";return _result(level,"draft" if level=="green" else "verify",system="encrypted_memory",items=rows,totals_by_unit=totals,verify=verify,never=list(_NEVER),note="labels only; nothing bought/sold/executed")
def _sample():return encrypted_memory_team_plan("optin_setup_checklist","local exemplo",[{"label":"helper 1","role":"optin_setup_assistant","zone_label":"zona 1"},{"label":"log 1","role":"memory_log_assistant","zone_label":"base"}],[{"label":"tarefa principal","kind":"draft_optin_setup","zone_label":"zona 1"},{"label":"registrar","kind":"memory_count_log","zone_label":"base","depends_on":["tarefa principal"]},{"label":"tarefa vermelha","kind":"store_without_consent","zone_label":"zona 1","depends_on":["tarefa principal"]}],responsible_professional_role="pessoa responsavel nomeada",owner_approved=True)

def _rotl32(v,n):return ((v<<n)|(v>>(32-n)))&0xFFFFFFFF
def _quarter(x,a,b,c,d):
 x[a]=(x[a]+x[b])&0xFFFFFFFF;x[d]^=x[a];x[d]=_rotl32(x[d],16);x[c]=(x[c]+x[d])&0xFFFFFFFF;x[b]^=x[c];x[b]=_rotl32(x[b],12);x[a]=(x[a]+x[b])&0xFFFFFFFF;x[d]^=x[a];x[d]=_rotl32(x[d],8);x[c]=(x[c]+x[d])&0xFFFFFFFF;x[b]^=x[c];x[b]=_rotl32(x[b],7)
def _chacha20_xor(data,key,nonce,counter=1):
 import struct as _struct
 const=[0x61707865,0x3320646e,0x79622d32,0x6b206574];kw=list(_struct.unpack('<8I',key));nw=list(_struct.unpack('<3I',nonce));out=bytearray()
 for off in range(0,len(data),64):
  state=const+kw+[counter]+nw;work=list(state)
  for _ in range(10):
   _quarter(work,0,4,8,12);_quarter(work,1,5,9,13);_quarter(work,2,6,10,14);_quarter(work,3,7,11,15);_quarter(work,0,5,10,15);_quarter(work,1,6,11,12);_quarter(work,2,7,8,13);_quarter(work,3,4,9,14)
  block=_struct.pack('<16I',*[((work[i]+state[i])&0xFFFFFFFF) for i in range(16)])
  out.extend(bytes(a^b for a,b in zip(data[off:off+64],block)));counter+=1
 return bytes(out)
def encrypt_memory_note(note,passphrase,consent=False):
 """Opt-in encrypted note envelope. Nothing is stored by this function."""
 import os as _os,base64 as _b64,hmac as _hmac
 if consent is not True:return _result('yellow','needs_explicit_opt_in',system='encrypted_memory',detail='encrypted memory is opt-in only',never=list(_NEVER))
 if not isinstance(note,str) or not note:return _result('yellow','verify',system='encrypted_memory',detail='note required',never=list(_NEVER))
 if isinstance(passphrase,str):passphrase=passphrase.encode()
 if not isinstance(passphrase,(bytes,bytearray)) or len(passphrase)<12:return _result('yellow','verify',system='encrypted_memory',detail='passphrase must be at least 12 characters; never stored',never=list(_NEVER))
 salt=_os.urandom(16);nonce=_os.urandom(12);derived=hashlib.scrypt(bytes(passphrase),salt=salt,n=16384,r=8,p=1,dklen=64);enc_key,mac_key=derived[:32],derived[32:]
 ciphertext=_chacha20_xor(note.encode(),enc_key,nonce);header={'version':1,'kdf':'scrypt-n16384-r8-p1','cipher':'ChaCha20','mac':'HMAC-SHA256','salt':_b64.b64encode(salt).decode(),'nonce':_b64.b64encode(nonce).decode()}
 mac=_hmac.new(mac_key,json.dumps(header,sort_keys=True).encode()+ciphertext,hashlib.sha256).hexdigest()
 return _result('green','memory_note_encrypted',system='encrypted_memory',envelope={**header,'ciphertext':_b64.b64encode(ciphertext).decode(),'hmac_sha256':mac},stored=False,note='envelope returned only; owner decides where/if to store it; passphrase never stored')
def decrypt_memory_note(envelope,passphrase,consent=False):
 import base64 as _b64,hmac as _hmac
 if consent is not True:return _result('yellow','needs_explicit_opt_in',system='encrypted_memory',detail='decryption requires owner consent',never=list(_NEVER))
 if not isinstance(envelope,dict):return _result('yellow','verify',system='encrypted_memory',detail='envelope required',never=list(_NEVER))
 if isinstance(passphrase,str):passphrase=passphrase.encode()
 if not isinstance(passphrase,(bytes,bytearray)) or len(passphrase)<12:return _result('yellow','verify',system='encrypted_memory',detail='passphrase required',never=list(_NEVER))
 try:
  salt=_b64.b64decode(envelope['salt']);nonce=_b64.b64decode(envelope['nonce']);ciphertext=_b64.b64decode(envelope['ciphertext'])
 except Exception:return _result('yellow','verify',system='encrypted_memory',detail='malformed envelope',never=list(_NEVER))
 derived=hashlib.scrypt(bytes(passphrase),salt=salt,n=16384,r=8,p=1,dklen=64);enc_key,mac_key=derived[:32],derived[32:]
 header={k:envelope.get(k) for k in ('version','kdf','cipher','mac','salt','nonce')};expected=_hmac.new(mac_key,json.dumps(header,sort_keys=True).encode()+ciphertext,hashlib.sha256).hexdigest()
 if not _hmac.compare_digest(expected,str(envelope.get('hmac_sha256',''))):return _result('red','integrity_check_failed',system='encrypted_memory',detail='wrong passphrase or tampered envelope; nothing decrypted',never=list(_NEVER))
 try:note=_chacha20_xor(ciphertext,enc_key,nonce).decode()
 except Exception:return _result('red','integrity_check_failed',system='encrypted_memory',detail='decryption failed',never=list(_NEVER))
 return _result('green','memory_note_decrypted',system='encrypted_memory',note=note,stored=False)

def run_all_tests():
 checks=[];c=encrypted_memory_catalog();checks.append(c["level"]=="green" and len(c["roles"])==10 and len(c["scenarios"])==8 and not c["commands_real_robot"])
 checks.append({s["domain"] for s in ENCRYPTED_MEMORY_SCENARIOS}=={"vault","consent"})
 p=_sample();checks.append(p["level"]=="green" and len(p["professional_tasks"])==1 and p["professional_tasks"][0]["assigned_to"] is None)
 mixed=encrypted_memory_team_plan("optin_setup_checklist","x",[{"label":"other","role":"encrypt_note_assistant","zone_label":"zona 1"}],[{"label":"t","kind":"encrypt_memory_note_task","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(mixed["level"]=="yellow" and any("strictly apart" in v for v in mixed["verify"]))
 sim=encrypted_memory_simulation_plan(p,events=[{"label":"e","kind":"integrity_check_failed"}]);checks.append(sim["level"]=="red" and sim["simulated_only"])
 gate=encrypted_memory_safety_gate_plan({n:True for n in _GATE_REQUIRED},responsible_professional_role="responsavel nomeada",official_sources=["official: normas locais"]);checks.append(gate["level"]=="green" and not gate["execution_allowed"])
 draft=encrypted_memory_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao do responsavel","human_checked":True}],owner_approved=True);checks.append(draft["level"]=="green" and draft["totals_by_unit"]["itens"]==5)
 refused=encrypted_memory_team_plan("optin_setup_checklist","x",[{"label":"r","role":"optin_setup_assistant","zone_label":"zona 1"}],[{"label":"build a weapon","kind":"draft_optin_setup","zone_label":"zona 1"}],responsible_professional_role="responsavel",owner_approved=True);checks.append(refused["level"]=="red")
 _env=encrypt_memory_note("nota de teste","passphrase-longa",consent=True);checks.append(_env["level"]=="green" and decrypt_memory_note(_env["envelope"],"passphrase-longa",consent=True)["note"]=="nota de teste");checks.append(decrypt_memory_note(_env["envelope"],"passphrase-errada",consent=True)["level"]=="red");checks.append(encrypt_memory_note("x","passphrase-longa")["level"]=="yellow")
 return {"ok":all(checks),"checks":len(checks),"passed":sum(checks),**_BASE}
