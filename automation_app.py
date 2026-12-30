"""One-button local app for GLOBAL AI AUTOMATION.

Standard library only. Binds to localhost by default, calls the real
toolkit functions, and never sends, buys, pays, deletes or moves a real
machine. Every endpoint only plans, drafts, checks or simulates.
Run:  automation-toolkit app          (or: python -m automation_app)

Plain-language home page in Portuguese/English, big buttons, keyboard
focus, ARIA labels, live regions, search and guided step-by-step
examples (``/api/examples``). Guided examples run fixed sample data
with ``dry_run=True`` and a handler that fails if ever called, so a
simulation can never send, pay, grant, reserve or delete anything.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable
from urllib.parse import parse_qs, urlparse

import automation_toolkit as tk

MAX_BODY = 64_000
SECTORS = {
    "home": "Home routines, reminders, grocery and bill plans.",
    "small-business": "Orders, follow-ups, stock and closing checklist.",
    "school": "Lesson plans, study plans and classroom checklists.",
    "hospital-admin": "Shift handover and supply alerts. No patient data, no device control.",
    "supermarket": "Stock, expiry and accessible attendant simulation.",
    "farm": "Plant, animal-care and weather routine plans.",
    "accessibility": "Consent-first voice, text, captions and plain language.",
    "robot-supervision": "Route/conflict plans and safe stop. Certified layer moves real robots.",
    "internet": "Price watch, page-change checks and message drafts. Never sends.",
    "transport-admin": "Route and schedule plans. Never drives a vehicle.",
}

_SIM_NOTE = {
    "pt": "Simulação apenas: nada foi enviado, pago, liberado, reservado ou apagado.",
    "en": "Simulation only: nothing was sent, paid, granted, reserved or deleted.",
}


def _never_called(action: Any) -> Any:  # pragma: no cover - safety tripwire
    raise AssertionError("simulation handler must never run: %r" % (action,))


_NEVER = {"default": _never_called}


def _jsonable(value: Any) -> Any:
    if dataclasses.is_dataclass(value):
        return {k: _jsonable(v) for k, v in dataclasses.asdict(value).items()}
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if hasattr(value, "isoformat"):
        return value.isoformat(timespec="minutes")
    return value


def _summarize(result: Any) -> dict:
    """Compact, honest summary of a supervised (dry-run) result."""
    summary: dict[str, Any] = {"status": getattr(result, "status", "unknown"),
                               "dry_run": True}
    for field in ("simulated_ids", "blocked_ids", "pending_approval_ids",
                  "awaiting_approval_ids", "conflict_ids", "noop_ids",
                  "suppressed_ids", "completed_ids", "sent_ids",
                  "granted_ids", "reserved_ids", "applied_ids", "ready_ids"):
        value = getattr(result, field, None)
        if value is not None:
            summary[field] = list(value)
    waves = getattr(result, "waves", None)
    if waves:
        summary["waves"] = [list(w.action_ids) for w in waves]
    if getattr(result, "critical_path", None):
        summary["critical_path"] = list(result.critical_path)
    if getattr(result, "audit_verified", None) is not None:
        summary["audit_verified"] = bool(result.audit_verified)
    return summary


# --- Guided examples: fixed sample data, dry_run only ---------------------

def _example_payment() -> dict:
    payment = {"id": "p1", "payer": "acc1", "payee": "loja", "amount": 100,
               "currency": "BRL", "method": "transfer", "requested_by": "ana"}
    account = [{"id": "acc1", "balance": 1000, "currency": "BRL",
                "daily_limit": 500}]
    approved = tk.authorize_supervised_payments(
        [payment], account, _NEVER, approvals={"p1": {"approved_by": "bob",
                          "payload_hash": tk.payment_approval_hash(payment)}},
        dry_run=True, now=1000)
    without = tk.authorize_supervised_payments(
        [payment], account, _NEVER, dry_run=True, now=1000)
    return {**_summarize(approved),
            "without_human_approval": _summarize(without)}


def _example_notification() -> dict:
    message = {"id": "m1", "recipient": "ana@example.com", "channel": "email",
               "subject": "Oi", "body": "Ola {name}",
               "variables": {"name": "Ana"}, "requested_by": "bob",
               "transactional": True}
    consent = [{"recipient": "ana@example.com", "channel": "email",
                "status": "opted_in", "updated_at": 900}]
    ok = tk.dispatch_supervised_notifications(
        [message], consent, (), _NEVER, approvals={"m1": "carol"},
        dry_run=True, now=1000, quiet_hours=None)
    opted_out = tk.dispatch_supervised_notifications(
        [{**message, "marketing": True, "transactional": False}],
        [{**consent[0], "status": "opted_out"}], (), _NEVER,
        dry_run=True, now=1000, quiet_hours=None)
    return {**_summarize(ok), "person_opted_out": _summarize(opted_out)}


def _example_capacity() -> dict:
    pool = [{"id": "cpu", "resource": "cpu", "capacity": 100, "unit": "vcpu",
             "cost_per_unit": 1, "environment": "staging"}]
    request = {"id": "c1", "pool_id": "cpu", "quantity": 10,
               "starts_at": 1000, "ends_at": 4600, "requested_by": "ana",
               "purpose": "carga planejada"}
    ok = tk.reserve_supervised_capacity(
        [request], pool, (), _NEVER, dry_run=True, now=1000)
    too_much = tk.reserve_supervised_capacity(
        [{**request, "quantity": 101}], pool, (), _NEVER,
        dry_run=True, now=1000)
    return {**_summarize(ok), "asking_more_than_exists": _summarize(too_much)}


def _example_conflict() -> dict:
    def record(value: int) -> dict:
        return {"id": "a", "type": "document", "target": "a",
                "fields": {"v": value}, "requested_by": "ana",
                "confidence": 0.95}
    result = tk.resolve_supervised_conflicts(
        [record(1)], [record(2)], [record(3)], _NEVER,
        dry_run=True, now=1000)
    return _summarize(result)


def _example_access() -> dict:
    request = {"id": "q1", "subject": "bia", "resource": "reports",
               "scopes": ["read"], "requested_by": "ana", "confidence": 0.95,
               "ttl_seconds": 3600, "justification": "auditoria mensal"}
    ok = tk.grant_supervised_access(
        [request], (), _NEVER, dry_run=True, now=1000)
    admin = tk.grant_supervised_access(
        [{**request, "scopes": ["admin"], "mfa_verified": True}], (),
        _NEVER, dry_run=True, now=1000)
    return {**_summarize(ok), "asking_for_admin": _summarize(admin)}


def _example_batch() -> dict:
    def action(action_id: str, **overrides: Any) -> dict:
        base = {"id": action_id, "type": "create",
                "target": action_id + ".txt", "requested_by": "ana",
                "environment": "development", "risk": 1, "confidence": 0.95,
                "amount": 10, "blast_radius": 1, "reversible": True,
                "undo": {"type": "delete"}, "payload": {},
                "duration_seconds": 1}
        base.update(overrides)
        return base
    plan = tk.plan_supervised_batch(
        [action("a"), action("b", depends_on=["a"]), action("c")], now=1000)
    return _summarize(plan)


def _example_reconciliation() -> dict:
    desired = [{"id": "a", "type": "file", "target": "a.txt",
                "fields": {"content": "oi"}}]
    result = tk.reconcile_supervised_state(
        desired, [], _NEVER, dry_run=True, now=1000)
    return _summarize(result)


def _sector_example(sector: str) -> Callable[[], dict]:
    def run() -> dict:
        profile = tk.SECTOR_PROFILES[sector]
        payload = {field: field + "-1" for field in profile["required"]}
        request = {"id": "s1", "operation": "update",
                   "target": payload[profile["required"][0]],
                   "requested_by": "ana", "environment": "staging",
                   "risk": 1, "payload": payload}
        result = tk.run_sector_workflow(
            sector, [request], _NEVER, dry_run=True, now=1000)
        return {"sector": sector, **_summarize(result)}
    return run


EXAMPLES: tuple[dict, ...] = (
    {"id": "supervised-payment", "category": "money",
     "title_pt": "Pagamento com aprovação humana",
     "title_en": "Payment with human approval",
     "plain_pt": "Antes de pagar, uma pessoa aprova. Sem aprovação, bloqueia.",
     "plain_en": "A person approves before any payment. No approval, blocked.",
     "steps_pt": ["Confira valor, quem recebe e o limite do dia.",
                  "Outra pessoa aprova (quem pediu não aprova).",
                  "Só então o pagamento poderia sair — aqui é só simulação."],
     "steps_en": ["Check amount, payee and the daily limit.",
                  "A different person approves (requester cannot approve).",
                  "Only then could it pay — here it is simulation only."],
     "keywords": "pagamento pagar dinheiro payment pay money aprovação approval",
     "run": _example_payment},
    {"id": "supervised-notification", "category": "messages",
     "title_pt": "Mensagem só para quem aceitou",
     "title_en": "Message only to people who opted in",
     "plain_pt": "Quem saiu da lista não recebe propaganda. Nada é enviado aqui.",
     "plain_en": "People who opted out get no marketing. Nothing is sent here.",
     "steps_pt": ["Confira se a pessoa aceitou receber.",
                  "Confira horário, limite e custo.",
                  "Envie só com aprovação — aqui é só simulação."],
     "steps_en": ["Check the person opted in.",
                  "Check quiet hours, rate limit and cost.",
                  "Send only with approval — here it is simulation only."],
     "keywords": "notificação mensagem email aviso notification message consent consentimento",
     "run": _example_notification},
    {"id": "supervised-capacity", "category": "operations",
     "title_pt": "Reservar capacidade sem passar do limite",
     "title_en": "Reserve capacity without overbooking",
     "plain_pt": "Pedir mais do que existe é bloqueado antes de reservar.",
     "plain_en": "Asking for more than exists is blocked before reserving.",
     "steps_pt": ["Veja quanto existe no total.",
                  "Reserve só uma parte, com hora de começo e fim.",
                  "Passou do total? Bloqueia — aqui é só simulação."],
     "steps_en": ["See how much exists in total.",
                  "Reserve only part of it, with start and end time.",
                  "Over the total? Blocked — here it is simulation only."],
     "keywords": "capacidade reserva limite capacity reserve pool cpu",
     "run": _example_capacity},
    {"id": "supervised-conflict", "category": "operations",
     "title_pt": "Duas versões diferentes: pessoa decide",
     "title_en": "Two different versions: a person decides",
     "plain_pt": "Se os dois lados mudaram o mesmo campo, nada é sobrescrito sozinho.",
     "plain_en": "If both sides changed the same field, nothing overwrites itself.",
     "steps_pt": ["Compare a versão antiga, a sua e a outra.",
                  "Mudanças em campos diferentes podem juntar.",
                  "Mesmo campo, valores diferentes: uma pessoa escolhe."],
     "steps_en": ["Compare the old version, yours and theirs.",
                  "Changes to different fields can merge.",
                  "Same field, different values: a person chooses."],
     "keywords": "conflito versões sincronizar conflict merge sync",
     "run": _example_conflict},
    {"id": "supervised-access", "category": "safety",
     "title_pt": "Acesso mínimo e temporário",
     "title_en": "Least-privilege, temporary access",
     "plain_pt": "Só leitura, por 1 hora. Pedir admin é bloqueado.",
     "plain_en": "Read-only, for 1 hour. Asking for admin is blocked.",
     "steps_pt": ["Peça só o acesso necessário, com motivo.",
                  "Defina quando o acesso acaba.",
                  "Admin ou acesso sem fim: bloqueia ou pede aprovação."],
     "steps_en": ["Ask only for the access needed, with a reason.",
                  "Set when the access expires.",
                  "Admin or endless access: blocked or needs approval."],
     "keywords": "acesso permissão admin access permission grant",
     "run": _example_access},
    {"id": "supervised-batch", "category": "operations",
     "title_pt": "Várias tarefas na ordem certa",
     "title_en": "Many tasks in the right order",
     "plain_pt": "A tarefa B espera a A. O plano mostra as ondas e como desfazer.",
     "plain_en": "Task B waits for A. The plan shows waves and rollback order.",
     "steps_pt": ["Liste as tarefas e quem depende de quem.",
                  "O plano agrupa o que pode ir junto.",
                  "Confira a ordem de desfazer antes de começar."],
     "steps_en": ["List tasks and what depends on what.",
                  "The plan groups what can run together.",
                  "Check the rollback order before starting."],
     "keywords": "lote tarefas ordem dependência batch tasks waves",
     "run": _example_batch},
    {"id": "supervised-reconciliation", "category": "operations",
     "title_pt": "Comparar o desejado com o real",
     "title_en": "Compare desired state with reality",
     "plain_pt": "Mostra o que falta criar ou corrigir, sem apagar nada sozinho.",
     "plain_en": "Shows what to create or fix, without deleting anything alone.",
     "steps_pt": ["Diga como deveria estar.",
                  "Compare com como está agora.",
                  "Confira o plano antes de aplicar qualquer mudança."],
     "steps_en": ["Say how it should be.",
                  "Compare with how it is now.",
                  "Review the plan before applying any change."],
     "keywords": "reconciliação estado desejado reconciliation desired state",
     "run": _example_reconciliation},
    {"id": "sector-education", "category": "sectors",
     "title_pt": "Setor: educação",
     "title_en": "Sector: education",
     "plain_pt": "Fluxo de escola com campos obrigatórios e supervisão.",
     "plain_en": "School workflow with required fields and supervision.",
     "steps_pt": ["Informe aluno e curso (dados de exemplo).",
                  "Campos faltando bloqueiam o fluxo.",
                  "Confira o resultado da simulação."],
     "steps_en": ["Provide student and course (sample data).",
                  "Missing fields block the workflow.",
                  "Review the simulation result."],
     "keywords": "escola educação aluno sector education school",
     "run": _sector_example("education")},
    {"id": "sector-retail", "category": "sectors",
     "title_pt": "Setor: loja / varejo",
     "title_en": "Sector: retail / shop",
     "plain_pt": "Fluxo de pedido de loja com supervisão, só simulação.",
     "plain_en": "Shop order workflow with supervision, simulation only.",
     "steps_pt": ["Informe pedido e cliente (dados de exemplo).",
                  "Dados sensíveis pedem aprovação ou bloqueiam.",
                  "Confira o resultado da simulação."],
     "steps_en": ["Provide order and customer (sample data).",
                  "Sensitive data needs approval or is blocked.",
                  "Review the simulation result."],
     "keywords": "loja varejo pedido sector retail shop order",
     "run": _sector_example("retail")},
    {"id": "sector-healthcare-admin", "category": "sectors",
     "title_pt": "Setor: saúde (só administração)",
     "title_en": "Sector: healthcare (admin only)",
     "plain_pt": "Só plano administrativo. Nunca comanda aparelho médico.",
     "plain_en": "Admin planning only. Never controls a medical device.",
     "steps_pt": ["Use só dados de exemplo, sem paciente real.",
                  "Profissional responsável confere o plano.",
                  "Aparelho médico: nunca comandado por este app."],
     "steps_en": ["Use sample data only, no real patient.",
                  "A responsible professional reviews the plan.",
                  "Medical devices: never controlled by this app."],
     "keywords": "saúde hospital healthcare hospital admin",
     "run": _sector_example("healthcare")},
)


def _fold(text: str) -> str:
    """Case/accent-insensitive fold, so 'notificacao' finds 'notificação'."""
    return "".join(c for c in unicodedata.normalize("NFKD", text.casefold())
                   if not unicodedata.combining(c))


def list_examples(query: str = "") -> dict:
    """Guided-example catalog (no runners), optionally searched."""
    folded = _fold(query.strip())
    found = []
    for example in EXAMPLES:
        haystack = _fold(" ".join(str(example[key]) for key in (
            "id", "category", "title_pt", "title_en", "plain_pt",
            "plain_en", "keywords")))
        if folded and folded not in haystack:
            continue
        found.append({key: value for key, value in example.items()
                      if key != "run"})
    return {"count": len(found), "examples": found, "note": _SIM_NOTE}


def run_example(example_id: str) -> dict:
    """Run one guided example on fixed sample data. Simulation only."""
    for example in EXAMPLES:
        if example["id"] == example_id:
            result = example["run"]()
            return {"id": example_id, "title_pt": example["title_pt"],
                    "title_en": example["title_en"],
                    "steps_pt": example["steps_pt"],
                    "steps_en": example["steps_en"],
                    "result": result, "note": _SIM_NOTE}
    raise ValueError("unknown example: " + example_id)


def status() -> dict:
    recipes = tk.list_recipes()
    return {"ok": True, "version": tk.__version__, "recipes": len(recipes),
            "languages": tk.translation_coverage_report()["language_count"],
            "sectors": sorted(SECTORS), "examples": len(EXAMPLES),
            "mode": "plan/draft/check/simulate only",
            "dangerous_switches": "off by default"}


def safety_lab() -> dict:
    """Run the safety quartet on fixed sample data (no real effect)."""
    actions = [
        {"id": "a", "type": "email", "target": "ana", "timestamp": 0},
        {"id": "b", "type": "email", "target": "ana", "timestamp": 30},
        {"id": "c", "type": "email", "target": "bob", "timestamp": 60},
    ]
    dedup = tk.deduplicate_actions(actions)
    executed = [
        {"id": "a", "type": "create_file", "target": "a.txt",
         "status": "completed", "undo": {"type": "delete_file"}},
        {"id": "b", "type": "send", "target": "ana",
         "status": "completed", "reversible": False},
    ]
    rollback = tk.rollback_plan(executed)
    chain = tk.build_audit_chain([
        {"id": "a", "type": "planned", "actor": "owner", "timestamp": 1},
        {"id": "b", "type": "approved", "actor": "owner", "timestamp": 2},
    ])
    ranked = tk.prioritize_actions([
        {"id": "safe", "impact": 4, "urgency": 4, "effort": 1, "risk": 0},
        {"id": "risky", "impact": 4, "urgency": 4, "effort": 1, "risk": 5},
    ], now=0)
    return {
        "deduplicate_actions": _jsonable(dedup),
        "rollback_plan": _jsonable(rollback),
        "audit_chain": {"records": len(chain), "head_hash": chain.head_hash,
                        "verify": chain.verify()},
        "prioritize_actions": _jsonable(ranked),
        "note": "Planning/checking only: nothing was executed, sent or deleted.",
    }


def handle(action: str, payload: dict) -> dict:
    """Dispatch one app action to the real toolkit. Raises ValueError."""
    if not isinstance(payload, dict):
        raise ValueError("payload must be a JSON object")
    if action == "status":
        return status()
    if action == "examples":
        return list_examples(str(payload.get("query") or ""))
    if action == "example":
        return run_example(str(payload.get("id") or ""))
    if action == "start":
        return _jsonable(tk.one_button_start(
            str(payload.get("owner") or "GLOBAL"),
            str(payload.get("purpose") or "home"),
            responsible_on_call=payload.get("responsible_on_call") is True,
            watcher_present=payload.get("watcher_present") is True,
            language=str(payload.get("language") or ""),
            country=str(payload.get("country") or ""),
            schedule=str(payload.get("schedule") or "")))
    if action == "reminder":
        result = tk.parse_reminder(str(payload.get("text") or ""))
        return {"what": result["what"],
                "when": result["when"].isoformat(timespec="minutes")}
    if action == "price":
        return _jsonable(tk.price_watch(
            float(payload["previous"]), float(payload["current"]),
            payload.get("target")))
    if action == "study":
        topics = [t.strip() for t in str(payload.get("topics") or "").split(",")
                  if t.strip()]
        return {"plan": _jsonable(tk.study_plan(
            topics, days=int(payload.get("days") or 7)))}
    if action == "level":
        level = str(payload.get("level") or "green")
        presets = {
            "green": dict(status="ok", risk="LOW", reversible=True),
            "yellow": dict(status="error", risk="LOW", reversible=True),
            "red": dict(status="ok", risk="HIGH", reversible=False),
        }
        if level not in presets:
            raise ValueError("level must be green, yellow or red")
        return _jsonable(tk.autonomous_by_exception_decision(**presets[level]))
    if action == "phrases":
        return _jsonable(tk.essential_phrase_pack(
            str(payload.get("language") or "pt")))
    if action == "sector":
        sector = str(payload.get("sector") or "home")
        if sector not in SECTORS:
            raise ValueError("unknown sector: " + sector)
        return {"sector": sector, "summary": SECTORS[sector],
                "guardrails": ["human in control",
                               "dangerous switches off by default",
                               "critical sectors: plans/checklists/alerts only"]}
    if action == "safety-lab":
        return safety_lab()
    if action == "recipes":
        query = str(payload.get("query") or "").casefold()
        found = [r for r in tk.list_recipes()
                 if query in (r["name"] + " " + r.get("description", "")).casefold()]
        return {"count": len(found), "recipes": found[:50]}
    raise ValueError("unknown action: " + action)


APP_HTML = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GLOBAL AI AUTOMATION — um botão / one button</title>
<style>
:root{color-scheme:dark}
*{box-sizing:border-box}
body{font-family:system-ui,sans-serif;margin:0;background:#0b1220;color:#f8fafc;
font-size:18px;line-height:1.55}
main{max-width:920px;margin:auto;padding:24px 18px 64px}
.card{background:#16233b;border:2px solid #3b82a6;border-radius:16px;
padding:20px;margin:18px 0}
button,.big-link{display:inline-flex;align-items:center;justify-content:center;
min-height:56px;padding:14px 22px;border:0;border-radius:12px;background:#38bdf8;
color:#082f49;font-weight:800;font-size:1.05rem;cursor:pointer;margin:8px 8px 0 0;
text-decoration:none}
button.secondary{background:#f8fafc;color:#0b1220}
button[aria-pressed="true"]{background:#facc15;color:#0b1220}
input,select{width:100%;min-height:52px;padding:12px;border-radius:10px;
border:2px solid #7dd3fc;background:#0b1220;color:#f8fafc;font-size:1rem}
label{display:block;margin:12px 0 4px;font-weight:700}
pre{white-space:pre-wrap;background:#050a14;color:#e0f2fe;padding:14px;
border-radius:10px;overflow:auto}
:focus-visible{outline:4px solid #facc15;outline-offset:3px}
.skip{position:absolute;left:-9999px;top:0;background:#facc15;color:#0b1220;
padding:12px 18px;font-weight:800}
.skip:focus{left:12px;top:12px;z-index:10}
.note{background:#052e16;border:2px solid #4ade80;border-radius:12px;padding:14px}
.example{border-top:2px solid #3b82a6;padding:16px 0}
.example:first-child{border-top:0}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
</style></head><body>
<a class="skip" href="#main" data-i18n="skip">Pular para o conteúdo</a>
<main id="main">
<h1>🌍 GLOBAL AI AUTOMATION</h1>
<p data-i18n="lead">O que você quer fazer hoje? Toque em um botão grande.
Você continua no controle.</p>
<p class="note" role="note" data-i18n="safe">Este app roda só no seu computador.
Nada é enviado, comprado, pago ou excluído. Tudo aqui só planeja ou simula.</p>
<p><span data-i18n="language">Idioma / Language:</span>
<button type="button" class="secondary" data-lang="pt" aria-pressed="true"
 aria-label="Português">Português</button>
<button type="button" class="secondary" data-lang="en" aria-pressed="false"
 aria-label="English">English</button></p>
<nav aria-label="Começar / Start">
<a class="big-link" href="#comecar" data-i18n="navStart">▶ Começar agora</a>
<a class="big-link" href="#exemplos" data-i18n="navExamples">Ver exemplos guiados</a>
<a class="big-link" href="#buscar" data-i18n="navSearch">Buscar ajuda</a></nav>

<section class="card" id="comecar" aria-labelledby="h-start">
<h2 id="h-start" data-i18n="startTitle">1. Começar</h2>
<label><span data-i18n="purpose">Para que você quer ajuda?</span>
<input id="purpose" value="rotinas de casa"></label>
<label><span data-i18n="langField">Idioma</span>
<input id="language" value="Portuguese"></label>
<label><span data-i18n="country">País</span>
<input id="country" value="Brazil"></label>
<button type="button" data-act="start" data-i18n="startBtn">▶ Começar</button>
<pre id="out-start" role="status" aria-live="polite"></pre></section>

<section class="card" id="exemplos" aria-labelledby="h-examples">
<h2 id="h-examples" data-i18n="examplesTitle">2. Exemplos guiados, passo a passo</h2>
<p data-i18n="examplesLead">Escolha um exemplo, leia os passos e toque em
“Testar em simulação”. Nada acontece de verdade.</p>
<form id="example-search" role="search">
<label><span data-i18n="exampleSearch">Buscar exemplo (ex.: pagamento, acesso, loja)</span>
<input id="example-query" type="search" autocomplete="off"></label>
<button type="submit" data-i18n="searchBtn">Buscar</button></form>
<div id="example-list" aria-live="polite"></div></section>

<section class="card" aria-labelledby="h-level">
<h2 id="h-level" data-i18n="levelTitle">3. Verde, amarelo, vermelho</h2>
<p data-i18n="levelLead">Verde: pode seguir. Amarelo: pessoa confere.
Vermelho: para e pede ajuda.</p>
<button type="button" data-level="green" data-i18n="green">🟢 Verde</button>
<button type="button" data-level="yellow" data-i18n="yellow">🟡 Amarelo</button>
<button type="button" data-level="red" data-i18n="red">🔴 Vermelho</button>
<pre id="out-level" role="status" aria-live="polite"></pre></section>

<section class="card" aria-labelledby="h-lab">
<h2 id="h-lab" data-i18n="labTitle">4. Laboratório de segurança</h2>
<p data-i18n="labLead">Duplicados, desfazer, auditoria e prioridade — só planejamento.</p>
<button type="button" data-act="safety-lab" data-i18n="labBtn">Rodar laboratório</button>
<pre id="out-safety-lab" role="status" aria-live="polite"></pre></section>

<section class="card" aria-labelledby="h-sector">
<h2 id="h-sector" data-i18n="sectorTitle">5. Setores</h2>
<label><span data-i18n="sectorField">Setor</span><select id="sector"></select></label>
<button type="button" data-act="sector" data-i18n="sectorBtn">Ver setor</button>
<pre id="out-sector" role="status" aria-live="polite"></pre></section>

<section class="card" aria-labelledby="h-phrases">
<h2 id="h-phrases" data-i18n="phrasesTitle">6. Frases essenciais (275 línguas)</h2>
<label><span data-i18n="phraseField">Código da língua</span>
<input id="lang" value="pt"></label>
<button type="button" data-act="phrases" data-i18n="phrasesBtn">Mostrar frases</button>
<pre id="out-phrases" role="status" aria-live="polite"></pre></section>

<section class="card" id="buscar" aria-labelledby="h-recipes">
<h2 id="h-recipes" data-i18n="recipesTitle">7. Buscar receitas</h2>
<form id="recipe-search" role="search">
<label><span data-i18n="recipeField">Buscar</span>
<input id="query" type="search" value="reminder"></label>
<button type="submit" data-i18n="searchBtn">Buscar</button></form>
<pre id="out-recipes" role="status" aria-live="polite"></pre></section>
<p id="status" role="status" aria-live="polite"></p></main>
<script>"use strict";
const $=id=>document.getElementById(id);
let lang="pt", examples=[];
const T={
pt:{skip:"Pular para o conteúdo",lead:"O que você quer fazer hoje? Toque em um botão grande. Você continua no controle.",
safe:"Este app roda só no seu computador. Nada é enviado, comprado, pago ou excluído. Tudo aqui só planeja ou simula.",
language:"Idioma / Language:",navStart:"▶ Começar agora",navExamples:"Ver exemplos guiados",navSearch:"Buscar ajuda",
startTitle:"1. Começar",purpose:"Para que você quer ajuda?",langField:"Idioma",country:"País",startBtn:"▶ Começar",
examplesTitle:"2. Exemplos guiados, passo a passo",
examplesLead:"Escolha um exemplo, leia os passos e toque em “Testar em simulação”. Nada acontece de verdade.",
exampleSearch:"Buscar exemplo (ex.: pagamento, acesso, loja)",searchBtn:"Buscar",tryBtn:"Testar em simulação",
none:"Nenhum exemplo encontrado. Tente outra palavra.",result:"Resultado da simulação: ",
levelTitle:"3. Verde, amarelo, vermelho",levelLead:"Verde: pode seguir. Amarelo: pessoa confere. Vermelho: para e pede ajuda.",
green:"🟢 Verde",yellow:"🟡 Amarelo",red:"🔴 Vermelho",labTitle:"4. Laboratório de segurança",
labLead:"Duplicados, desfazer, auditoria e prioridade — só planejamento.",labBtn:"Rodar laboratório",
sectorTitle:"5. Setores",sectorField:"Setor",sectorBtn:"Ver setor",
phrasesTitle:"6. Frases essenciais (275 línguas)",phraseField:"Código da língua",phrasesBtn:"Mostrar frases",
recipesTitle:"7. Buscar receitas",recipeField:"Buscar",loading:"…",error:"Erro local: "},
en:{skip:"Skip to content",lead:"What do you want to do today? Tap one big button. You stay in control.",
safe:"This app runs only on your computer. Nothing is sent, bought, paid or deleted. Everything here only plans or simulates.",
language:"Idioma / Language:",navStart:"▶ Start now",navExamples:"See guided examples",navSearch:"Search for help",
startTitle:"1. Start",purpose:"What do you want help with?",langField:"Language",country:"Country",startBtn:"▶ Start",
examplesTitle:"2. Guided examples, step by step",
examplesLead:"Pick an example, read the steps and tap “Try simulation”. Nothing really happens.",
exampleSearch:"Search examples (e.g. payment, access, shop)",searchBtn:"Search",tryBtn:"Try simulation",
none:"No example found. Try another word.",result:"Simulation result: ",
levelTitle:"3. Green, yellow, red",levelLead:"Green: can proceed. Yellow: a person checks. Red: stop and ask for help.",
green:"🟢 Green",yellow:"🟡 Yellow",red:"🔴 Red",labTitle:"4. Safety lab",
labLead:"Duplicates, undo, audit and priority — planning only.",labBtn:"Run safety lab",
sectorTitle:"5. Sectors",sectorField:"Sector",sectorBtn:"View sector",
phrasesTitle:"6. Essential phrases (275 languages)",phraseField:"Language code",phrasesBtn:"Show phrases",
recipesTitle:"7. Search recipes",recipeField:"Search",loading:"…",error:"Local error: "}};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
async function call(action,payload,out){out.textContent=T[lang].loading;
 try{const r=await fetch("/api/"+action,{method:"POST",
 headers:{"Content-Type":"application/json"},body:JSON.stringify(payload||{})});
 const data=await r.json();out.textContent=JSON.stringify(data.result||data,null,2);return data;}
 catch(e){out.textContent=T[lang].error+e;}}
function renderExamples(){const box=$("example-list");box.innerHTML="";
 if(!examples.length){box.textContent=T[lang].none;return;}
 examples.forEach(ex=>{const div=document.createElement("article");
  div.className="example";
  const steps=ex["steps_"+lang].map(s=>"<li>"+esc(s)+"</li>").join("");
  div.innerHTML="<h3>"+esc(ex["title_"+lang])+"</h3><p>"+esc(ex["plain_"+lang])+
   "</p><ol>"+steps+"</ol>";
  const btn=document.createElement("button");btn.type="button";
  btn.textContent=T[lang].tryBtn;btn.setAttribute("aria-label",
   T[lang].tryBtn+": "+ex["title_"+lang]);
  const out=document.createElement("pre");out.setAttribute("role","status");
  out.setAttribute("aria-live","polite");
  btn.onclick=async()=>{const data=await call("example",{id:ex.id},out);
   if(data&&data.result){out.textContent=T[lang].result+
    data.result.result.status+" — "+data.result.note[lang]+"\\n"+
    JSON.stringify(data.result.result,null,2);}};
  div.appendChild(btn);div.appendChild(out);box.appendChild(div);});}
async function loadExamples(){const q=$("example-query").value;
 const r=await fetch("/api/examples?q="+encodeURIComponent(q));
 const data=await r.json();examples=data.result.examples;renderExamples();}
function setLang(next){lang=next;document.documentElement.lang=next==="pt"?"pt-BR":"en";
 document.querySelectorAll("[data-i18n]").forEach(el=>{
  const key=el.dataset.i18n;if(T[lang][key])el.textContent=T[lang][key];});
 document.querySelectorAll("[data-lang]").forEach(b=>
  b.setAttribute("aria-pressed",String(b.dataset.lang===lang)));
 renderExamples();}
document.querySelectorAll("[data-lang]").forEach(b=>b.onclick=()=>setLang(b.dataset.lang));
document.querySelectorAll("[data-act]").forEach(b=>b.onclick=()=>{
 const a=b.dataset.act;const payload=
  a==="start"?{purpose:$("purpose").value,language:$("language").value,country:$("country").value,watcher_present:true}:
  a==="sector"?{sector:$("sector").value}:
  a==="phrases"?{language:$("lang").value}:
  a==="recipes"?{query:$("query").value}:{};
 call(a,payload,$("out-"+a));});
document.querySelectorAll("[data-level]").forEach(b=>b.onclick=()=>
 call("level",{level:b.dataset.level},$("out-level")));
$("example-search").onsubmit=e=>{e.preventDefault();loadExamples();};
$("example-query").addEventListener("input",loadExamples);
$("recipe-search").onsubmit=e=>{e.preventDefault();
 call("recipes",{query:$("query").value},$("out-recipes"));};
fetch("/api/status",{method:"POST",headers:{"Content-Type":"application/json"},body:"{}"})
 .then(r=>r.json()).then(s=>{s=s.result;$("status").textContent=
  "Versão / Version "+s.version+" · "+s.recipes+" receitas/recipes · "+
  s.languages+" línguas/languages · "+s.examples+" exemplos/examples · "+s.mode;
  s.sectors.forEach(x=>{const o=document.createElement("option");o.value=o.textContent=x;
  $("sector").appendChild(o);});});
loadExamples();
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    server_version = "GlobalAIAutomationApp"

    def log_message(self, *args):  # keep the owner's terminal clean
        pass

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False,
                          default=str).encode("utf-8")
        self._send(code, body, "application/json; charset=utf-8")

    def _host_allowed(self) -> bool:
        """Against DNS rebinding: on loopback, only loopback names."""
        if self.server.server_address[0] not in ("127.0.0.1", "::1"):
            return True  # the owner chose to expose the app
        host = (self.headers.get("Host") or "").strip().lower()
        name = (host[1:host.find("]")] if host.startswith("[")
                else host.rsplit(":", 1)[0])
        return name in ("127.0.0.1", "localhost", "::1")

    def do_GET(self) -> None:
        if not self._host_allowed():
            self._send_json(403, {"ok": False, "error": "host not allowed"})
            return
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self._send(200, APP_HTML.encode("utf-8"),
                       "text/html; charset=utf-8")
        elif parsed.path == "/api/examples":
            query = parse_qs(parsed.query).get("q", [""])[0]
            self._send_json(200, {"ok": True, "result": list_examples(query)})
        elif parsed.path == "/api/example":
            example_id = parse_qs(parsed.query).get("id", [""])[0]
            try:
                self._send_json(200, {"ok": True,
                                      "result": run_example(example_id)})
            except ValueError as error:
                self._send_json(400, {"ok": False, "error": str(error)})
        else:
            self._send_json(404, {"ok": False, "error": "not found"})

    def do_POST(self) -> None:
        if not self.path.startswith("/api/"):
            self._send_json(404, {"ok": False, "error": "not found"})
            return
        if not self._host_allowed():
            self._send_json(403, {"ok": False, "error": "host not allowed"})
            return
        # JSON only: another website cannot send it without a CORS
        # preflight, which this server never grants.
        kind = (self.headers.get("Content-Type") or "").split(";")[0]
        if kind.strip().lower() != "application/json":
            self._send_json(415, {"ok": False, "error": "send application/json"})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = -1
        if length < 0:
            # read(-1) would block the thread until the client leaves.
            self._send_json(400, {"ok": False, "error": "invalid Content-Length"})
            return
        if length > MAX_BODY:
            self._send_json(413, {"ok": False, "error": "body too large"})
            return
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
            result = handle(self.path[len("/api/"):], payload)
            self._send_json(200, {"ok": True, "result": result})
        except (ValueError, KeyError, TypeError) as error:
            self._send_json(400, {"ok": False, "error": str(error)})
        except Exception:  # answer instead of dropping the connection
            self._send_json(500, {"ok": False, "error": "internal error"})


def serve(host: str = "127.0.0.1", port: int = 8765) -> None:
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"GLOBAL AI AUTOMATION app: http://{host}:{port}/  (Ctrl+C stops)")
    print("Local only by default. Nothing is sent, bought, paid or deleted.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="automation-app")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args(argv)
    serve(args.host, args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
