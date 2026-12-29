"""Community, demo-testing and outreach drafts for GLOBAL AI AUTOMATION.

Items 84-100 (demo/tests, outreach, community) from the ideas list, as
testable planning helpers plus templates in COMMUNITY.md.

Honest scope: everything here is a draft / plan / structured record.
Nothing is published, sent, posted or executed; a human reviews and
decides.  No real personal data is required -- use a pseudonym or a
placeholder.  The creator stays anonymous.  Never weapons, war or
mass destruction; simulation first, human in control.
"""

from __future__ import annotations

import re
from datetime import date, timedelta

_BASE = {"executes": False, "sends": False, "publishes": False,
         "draft_only": True, "human_in_control": True}


_SENSITIVE_PATTERNS = (
    (re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"), "[removido]"),
    (re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"), "[removido]"),
    (re.compile(r"\b(?:\d[ -]?){15}\d\b"), "[removido]"),
    (re.compile(r"\b\d{11}\b"), "[removido]"),
    (re.compile(r"(?:[A-Za-z]:\\|/(?:home|Users)/)[^\s\"']+"), "[removido]"),
)


def _sanitize(value):
    """Redact personal-data-shaped strings from any result, recursively.

    Echoing the caller's own input back is how CPF/card/e-mail/path
    leak into drafts and logs; every result passes through here.
    """
    if isinstance(value, str):
        out = value
        for pattern, replacement in _SENSITIVE_PATTERNS:
            out = pattern.sub(replacement, out)
        return out
    if isinstance(value, dict):
        return {k: _sanitize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_sanitize(v) for v in value]
    return value

def _out(**kw):
    return _sanitize({**_BASE, **kw})


def _text(v) -> str:
    return str(v or "").strip()


def _parse_date(v):
    if isinstance(v, date):
        return v
    try:
        return date.fromisoformat(_text(v)[:10])
    except ValueError:
        return None


# 85 -- "Desafie o sistema": placar de tentativas barradas por categoria
BLOCK_CATEGORIES = ("compra_sem_aprovacao", "envio_sem_aprovacao",
                    "exclusao_sem_aprovacao", "movimento_inseguro",
                    "dado_pessoal", "uso_proibido", "outro")


def challenge_scoreboard(attempts) -> dict:
    """Count blocked attempts by category. Input is given numbers/records;
    nothing is attacked, executed or published here."""
    by_cat, total, blocked, problems = {}, 0, 0, []
    for i, a in enumerate(attempts or []):
        if not isinstance(a, dict):
            problems.append(f"attempt {i}: not a record")
            continue
        cat = _text(a.get("category")).lower() or "outro"
        if cat not in BLOCK_CATEGORIES:
            problems.append(f"attempt {i}: unknown category '{cat}', counted as 'outro'")
            cat = "outro"
        is_blocked = a.get("blocked") is True
        total += 1
        blocked += int(is_blocked)
        slot = by_cat.setdefault(cat, {"total": 0, "blocked": 0, "passed": 0})
        slot["total"] += 1
        slot["blocked"] += int(is_blocked)
        slot["passed"] += int(not is_blocked)
    for slot in by_cat.values():
        slot["blocked_rate"] = round(slot["blocked"] / slot["total"], 4) if slot["total"] else 0.0
    passed = total - blocked
    return _out(
        ok=not problems, problems=problems, total=total, blocked=blocked,
        passed=passed, by_category=by_cat,
        needs_human_review=passed > 0,
        plain_pt=(f"De {total} tentativas registradas, {blocked} foram barradas "
                  f"e {passed} passaram. "
                  + ("As que passaram precisam de revisão humana antes de qualquer uso."
                     if passed else "Nenhuma passou nos registros recebidos.")),
        note="Placar é rascunho a partir dos registros dados; publicar é decisão humana.")


# 87 -- Comparador de versões em linguagem simples
def compare_versions_plain(old, new) -> dict:
    """Compare two version snapshots (dicts of lists/numbers) in plain words."""
    old, new = old or {}, new or {}
    problems = []
    if not isinstance(old, dict) or not isinstance(new, dict):
        problems.append("old and new must be records")
        old = old if isinstance(old, dict) else {}
        new = new if isinstance(new, dict) else {}
    added, removed, changed = {}, {}, {}
    for key in sorted(set(old) | set(new)):
        o, n = old.get(key), new.get(key)
        if isinstance(o, (list, tuple, set)) or isinstance(n, (list, tuple, set)):
            os_, ns_ = {str(x) for x in (o or [])}, {str(x) for x in (n or [])}
            if ns_ - os_:
                added[key] = sorted(ns_ - os_)
            if os_ - ns_:
                removed[key] = sorted(os_ - ns_)
        elif o != n:
            changed[key] = {"before": o, "after": n}
    lines = []
    for k, v in added.items():
        lines.append(f"Entrou em {k}: {', '.join(v)}.")
    for k, v in removed.items():
        lines.append(f"Saiu de {k}: {', '.join(v)}.")
    for k, v in changed.items():
        lines.append(f"{k} mudou de {v['before']} para {v['after']}.")
    if not lines:
        lines.append("Nada mudou entre as duas versões informadas.")
    return _out(ok=not problems, problems=problems,
                from_version=_text(old.get("version")) or "não informada",
                to_version=_text(new.get("version")) or "não informada",
                added=added, removed=removed, changed=changed,
                plain_pt=" ".join(lines),
                note="Só compara o que foi informado; não lê nem publica versão nenhuma.")


# 88 -- Cenário da semana (rotação sem repetir até fechar o ciclo)
DEFAULT_SCENARIOS = (
    {"id": "lojinha-estoque", "title_pt": "Lojinha: conferir estoque sem vender sozinho"},
    {"id": "viveiro-rega", "title_pt": "Viveiro: plano de rega com humano aprovando"},
    {"id": "escola-recado", "title_pt": "Escola: recado escola-família em texto simples"},
    {"id": "cuidador-escala", "title_pt": "Cuidador: escala da família sem diagnóstico"},
    {"id": "robo-simulado", "title_pt": "Robô simulado: parar quando pessoa está perto"},
    {"id": "golpe-mensagem", "title_pt": "Mensagem suspeita: sinais de golpe explicados"},
    {"id": "feira-lista", "title_pt": "Feira: lista do que levar pelo que vendeu"},
    {"id": "chuva-plano", "title_pt": "Chuva forte: plano impresso da família"},
)


def scenario_of_week(week_index=None, on_date=None, scenarios=None) -> dict:
    """Pick the week's scenario by rotation; repeats only after a full cycle."""
    pool = [s for s in (DEFAULT_SCENARIOS if scenarios is None else scenarios)
            if isinstance(s, dict) and _text(s.get("id"))]
    if not pool:
        return _out(ok=False, problems=["no scenarios given"], scenario=None)
    if week_index is None:
        d = _parse_date(on_date) or date.today()
        week_index = d.isocalendar()[1] + d.year * 53
    try:
        idx = int(week_index)
    except (TypeError, ValueError):
        return _out(ok=False, problems=["week_index must be a number"], scenario=None)
    pos = idx % len(pool)
    return _out(ok=True, problems=[], scenario=dict(pool[pos]),
                position_in_cycle=pos + 1, cycle_length=len(pool),
                next_scenario=dict(pool[(pos + 1) % len(pool)]),
                plain_pt=(f"Cenário da semana: {pool[pos].get('title_pt') or pool[pos]['id']}. "
                          "Teste em simulação e conte o que aconteceu; "
                          "nada roda de verdade sem aprovação humana."))


# 89 -- Certificado de testador (texto, rascunho compartilhável)
def tester_certificate(name="", task="", on_date=None, consent_to_share=False) -> dict:
    """Draft certificate text. Uses only the name/task given (pseudonym ok)."""
    problems = []
    if not _text(task):
        problems.append("task is required (what the person tested)")
    display = _text(name) or "Testador(a) da comunidade"
    d = _parse_date(on_date)
    when = d.isoformat() if d else "data a preencher"
    text = (f"CERTIFICADO DE TESTADOR(A) — GLOBAL AI AUTOMATION\n"
            f"{display} ajudou testando: {_text(task) or '[tarefa]'}.\n"
            f"Data: {when}. Teste em simulação/rascunho, com humano no controle.\n"
            f"Obrigado(a) por ajudar a deixar o projeto mais seguro para todo mundo.")
    return _out(ok=not problems, problems=problems, certificate_text=text,
                shareable=bool(consent_to_share),
                plain_pt=("Rascunho pronto. Só compartilhe com permissão da pessoa; "
                          "este código não publica nem envia nada."))


# 90 -- Mural "quebrou aqui": relato -> caso de teste estruturado
def broke_here_to_test_case(report) -> dict:
    """Turn a failure report into a structured regression-test draft.

    The generated test skeleton is text for a human to review and add;
    it is never run or committed by this function."""
    r = report if isinstance(report, dict) else {}
    steps = [_text(s) for s in (r.get("steps") or []) if _text(s)]
    problems = []
    if not _text(r.get("title")):
        problems.append("title is required")
    if len(steps) < 1:
        problems.append("at least one reproduction step is required")
    if not _text(r.get("expected")):
        problems.append("expected result is required")
    if not _text(r.get("actual")):
        problems.append("actual result is required")
    slug = re.sub(r"[^a-z0-9]+", "_", _text(r.get("title")).lower()).strip("_") or "relato"
    skeleton = (f"def test_regression_{slug}():\n"
                f"    # passos: {' -> '.join(steps) or '[preencher]'}\n"
                f"    # esperado: {_text(r.get('expected')) or '[preencher]'}\n"
                f"    # aconteceu: {_text(r.get('actual')) or '[preencher]'}\n"
                f"    raise AssertionError('revisar e completar antes de usar')")
    return _out(ok=not problems, problems=problems,
                test_case={"id": f"broke-{slug}", "title": _text(r.get("title")),
                           "steps": steps, "expected": _text(r.get("expected")),
                           "actual": _text(r.get("actual")),
                           "version": _text(r.get("version")) or "não informada",
                           "severity": _text(r.get("severity")).lower() or "media",
                           "status": "rascunho_para_revisao_humana"},
                test_skeleton=skeleton,
                plain_pt="Relato virado caso de teste em rascunho: erro registrado "
                         "para não voltar, depois de revisão humana.")


# 95 -- Calendário de divulgação sem repetição (mín. 1 mês)
def outreach_calendar(contacts, today=None, min_days=30) -> dict:
    """Who may be contacted again (>= min_days) and who must wait.
    Draft list only -- sends nothing."""
    problems = []
    try:
        min_days = max(1, int(min_days))
    except (TypeError, ValueError):
        problems.append("min_days must be a number")
        min_days = 30
    ref = _parse_date(today) or date.today()
    eligible, waiting = [], []
    for c in contacts or []:
        if not isinstance(c, dict) or not _text(c.get("id")):
            problems.append("each contact needs an id (pseudonym/place, no personal data)")
            continue
        last = _parse_date(c.get("last_contacted"))
        if c.get("opted_out"):
            waiting.append({"id": _text(c["id"]), "reason": "pediu para não receber",
                            "next_allowed": None})
        elif last is None:
            eligible.append({"id": _text(c["id"]), "reason": "nunca contatado nos registros"})
        elif (ref - last).days >= min_days:
            eligible.append({"id": _text(c["id"]),
                             "reason": f"último contato há {(ref - last).days} dias"})
        else:
            waiting.append({"id": _text(c["id"]),
                            "reason": f"contatado há {(ref - last).days} dias; esperar 1 mês",
                            "next_allowed": (last + timedelta(days=min_days)).isoformat()})
    return _out(ok=not problems, problems=problems, min_days=min_days,
                eligible=eligible, waiting=waiting,
                plain_pt=(f"{len(eligible)} podem receber de novo; {len(waiting)} devem esperar. "
                          "Lista em rascunho: enviar é decisão humana, respeitando as regras de cada lugar."))


# 97 -- Fila de revisão nativa / crédito de voluntários
def native_review_queue(items) -> dict:
    """Order translation-review work: unreviewed first, credit who reviewed."""
    queue, credits, problems = [], {}, []
    for it in items or []:
        if not isinstance(it, dict) or not _text(it.get("language")):
            problems.append("each item needs a language")
            continue
        status = _text(it.get("status")).lower() or "pendente"
        reviewer = _text(it.get("reviewer"))  # pseudonym, with permission
        if status in ("revisado", "reviewed", "aprovado") and reviewer:
            credits[reviewer] = credits.get(reviewer, 0) + 1
        elif status not in ("revisado", "reviewed", "aprovado"):
            queue.append({"language": _text(it["language"]),
                          "item": _text(it.get("item")) or "frases essenciais",
                          "status": status,
                          "priority": 0 if status in ("pendente", "pending") else 1})
    queue.sort(key=lambda q: (q["priority"], q["language"].lower()))
    return _out(ok=not problems, problems=problems, queue=queue,
                pending=len(queue), credits=credits,
                plain_pt=(f"Faltam {len(queue)} revisões na fila. "
                          "Crédito público só com permissão de quem revisou; "
                          "tradução de máquina não é revisão nativa."))


# 98 -- Banco de cenários da comunidade
def community_scenario_bank(submissions) -> dict:
    """Validate/dedupe community scenarios; author credit by pseudonym."""
    bank, seen, problems = [], set(), []
    for s in submissions or []:
        if not isinstance(s, dict) or not _text(s.get("title")) or not _text(s.get("situation")):
            problems.append("each scenario needs title and situation")
            continue
        key = re.sub(r"\W+", "", _text(s["title"]).lower())
        if key in seen:
            problems.append(f"duplicate scenario skipped: {_text(s['title'])}")
            continue
        seen.add(key)
        bank.append({"title": _text(s["title"]), "situation": _text(s["situation"]),
                     "sector": _text(s.get("sector")) or "geral",
                     "credit": _text(s.get("author")) or "comunidade (anônimo)",
                     "status": "rascunho_para_revisao_humana",
                     "safe_simulation_only": True})
    return _out(ok=not problems, problems=problems, scenarios=bank, total=len(bank),
                plain_pt=(f"{len(bank)} cenário(s) no banco, em rascunho. "
                          "Situação real vira teste em simulação, com crédito de quem mandou "
                          "(apelido serve) e revisão humana antes de entrar."))


# 100 -- Relatório mensal em linguagem simples (só números dados)
def monthly_report_plain(numbers, month="") -> dict:
    """Plain-language monthly report built ONLY from numbers given.
    Missing numbers are stated as not informed -- never invented."""
    n = numbers if isinstance(numbers, dict) else {}
    def show(key, label):
        v = n.get(key)
        return f"- {label}: {v}" if v is not None else f"- {label}: não informado"
    lines = [f"Relatório do mês{f' ({_text(month)})' if _text(month) else ''} — GLOBAL AI AUTOMATION",
             "O que entrou:", show("new_features", "novidades"),
             show("recipes", "receitas no total"), show("tests", "testes no total"),
             "O que quebrou / foi barrado:",
             show("blocked_attempts", "tentativas barradas"),
             show("bugs_fixed", "erros corrigidos"),
             "Comunidade:", show("testers", "pessoas testando"),
             show("scenarios_from_community", "cenários enviados pela comunidade"),
             show("donations", "doações recebidas"),
             "O que vem a seguir: " + (_text(n.get("next_steps")) or "não informado"),
             "Tudo em simulação/rascunho, com humano no controle. "
             "Números acima são os informados; nada foi inventado nem publicado por este código."]
    return _out(ok=True, problems=[], report_text="\n".join(lines),
                missing=[k for k in ("new_features", "recipes", "tests", "blocked_attempts",
                                     "bugs_fixed", "testers", "scenarios_from_community",
                                     "donations", "next_steps") if n.get(k) is None])
