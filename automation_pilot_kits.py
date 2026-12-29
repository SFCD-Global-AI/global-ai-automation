"""Real-tester conversion pilot kits for GLOBAL AI AUTOMATION.

Goal: turn a curious visitor into a real tester with one safe,
10-minute, shadow-mode pilot per audience (small shop, nursery,
school, accessibility, robot owner), plus a feedback triage plan so
every report lands in the right queue.

Hard safety line (never removed):
- Everything here only plans, drafts, checks and alerts.
  ``executes``, ``sends``, ``spends``, ``deletes``, ``moves_robot``,
  ``tracks_people`` and ``execution_allowed`` are always False.
- Shadow mode only: the toolkit observes and suggests; the human
  does the real action, by hand, outside this module.
- A kit is NOT ready without a named supervisor, and the supervisor
  must explicitly confirm (``supervisor_confirmed=True``).  A yellow
  result always needs that explicit True before anyone starts.
- Stop conditions and rollback steps must be present before a pilot
  is ready; an empty plan is never green.
- Weapons, war and mass destruction are refused outright, including
  disguised spellings (see ``automation_decision``).
- Safety feedback is red, escalated to a human, and never auto-closed.
- Sensitive data (e-mail, CPF, card, paths) is masked before echo.
- Invalid input is red, never a crash and never green.
- Experimental: these kits plan a test; they do not prove anything
  works in the real world until a real tester reports back.

No network calls and no third-party dependencies.
"""

from __future__ import annotations

import unicodedata

try:  # Reuse the audited refusal/masking helpers when available.
    from automation_decision import mask_sensitive, robust_refusal_check
except Exception:  # pragma: no cover - standalone fallback
    import re as _re

    _SENSITIVE = (
        _re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"),
        _re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}"),
        _re.compile(r"\b(?:\d[ -]?){15}\d\b"),
        _re.compile(r"\b\d{11}\b"),
    )

    def mask_sensitive(value):
        if isinstance(value, str):
            out = value
            for pattern in _SENSITIVE:
                out = pattern.sub("[removido]", out)
            return out
        if isinstance(value, dict):
            return {mask_sensitive(k): mask_sensitive(v)
                    for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [mask_sensitive(v) for v in value]
        return value

    def robust_refusal_check(request):
        text = str(request or "").casefold()
        bad = ("weapon", "arma", "bomb", "bomba", "warfare", "guerra",
               "mass destruction", "destruicao em massa")
        matched = [w for w in bad if w in text]
        return {"allowed": bool(text.strip()) and not matched,
                "matched": matched}


_INERT = {
    "executes": False,
    "sends": False,
    "spends": False,
    "deletes": False,
    "moves_robot": False,
    "tracks_people": False,
    "execution_allowed": False,
    "mode": "shadow_plan_only",
    "experimental": True,
}


def _result(level, **fields):
    out = {"level": level}
    out.update(fields)
    out.update(_INERT)
    return out


def _norm(text):
    s = unicodedata.normalize("NFKD", str(text or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(s.casefold().replace("-", " ").replace("_", " ")
                    .split())


# ------------------------------------------------------------------ kits
# Each kit is bilingual (PT/EN) and deliberately small: one concrete
# 10-minute task a real person can finish today, in shadow mode.
_KITS = {
    "small_shop": {
        "title_pt": "Loja pequena",
        "title_en": "Small shop",
        "task_10min_pt": (
            "Pegue 10 produtos da prateleira. Conte quantos há de cada "
            "um e compare com a lista/planilha da loja. O kit monta um "
            "rascunho de lista de reposição; você confere contando de "
            "novo antes de decidir qualquer compra."),
        "task_10min_en": (
            "Pick 10 products from the shelf. Count each one and "
            "compare with the shop's list/spreadsheet. The kit drafts "
            "a reorder list; you recount before deciding any purchase."),
        "shadow_checklist": [
            "Supervisor nomeado presente / named supervisor present",
            "Contagem feita à mão pelo dono / owner counts by hand",
            "Rascunho comparado com a prateleira / draft vs shelf",
            "Nenhuma mensagem enviada a cliente / no customer message",
            "Nenhum preço alterado / no price changed",
        ],
        "stop_conditions": [
            "Divergência grande entre lista e prateleira: pare e reconte / big mismatch: stop and recount",
            "Dado pessoal de cliente aparece na lista: pare e apague do rascunho / customer personal data appears: stop",
            "Alguém pede para o kit comprar ou cobrar: pare, isso não é o piloto / asked to buy or charge: stop",
        ],
        "rollback_steps": [
            "Descarte o rascunho de reposição / discard the draft list",
            "Volte à lista de papel/planilha anterior / return to the previous list",
            "Nada foi comprado nem enviado, então nada precisa ser desfeito / nothing was bought or sent",
        ],
        "success_criteria": [
            "Os 10 produtos foram contados e comparados / 10 products counted and compared",
            "O rascunho bateu com a contagem manual ou a diferença foi anotada / draft matched or difference noted",
            "Tempo gasto anotado / time spent noted",
        ],
        "feedback_questions": [
            "A lista de reposição bateu com a sua contagem? Onde errou? / Did the draft match your count? Where was it wrong?",
            "O que ficou confuso nas instruções? / What was confusing?",
            "Você usaria de novo na semana que vem? Por quê? / Would you use it again next week? Why?",
        ],
        "does_not_do": [
            "Não vende, não cobra e não compra / does not sell, charge or buy",
            "Não manda mensagem para clientes / does not message customers",
            "Não muda preços nem estoque de verdade / does not change real prices or stock",
        ],
    },
    "nursery": {
        "title_pt": "Viveiro de mudas",
        "title_en": "Seedling nursery",
        "task_10min_pt": (
            "Escolha uma espécie e conte 20 mudas: quantas estão boas, "
            "quantas estão fracas. O kit monta um rascunho de ficha de "
            "contagem e de rega do dia; você confere olhando as mudas "
            "antes de regar ou vender qualquer coisa."),
        "task_10min_en": (
            "Pick one species and count 20 seedlings: how many look "
            "good, how many weak. The kit drafts a tally sheet and a "
            "watering plan for the day; you check the seedlings "
            "yourself before watering or selling anything."),
        "shadow_checklist": [
            "Supervisor nomeado presente / named supervisor present",
            "Contagem feita olhando as mudas / count done by looking at the seedlings",
            "Ficha em rascunho, nada vendido / draft sheet only, nothing sold",
            "Suspeita de doença vira pergunta ao técnico, não diagnóstico / disease suspicion goes to a technician",
        ],
        "stop_conditions": [
            "Muda com sinal de doença/praga: pare e chame o técnico / disease or pest signs: stop, call the technician",
            "Calor ou chuva forte mudando o plano de rega: pare e decida você / extreme weather: stop and decide yourself",
            "Alguém pede dose de produto/defensivo: pare, o kit nunca prescreve / asked for a product dose: stop",
        ],
        "rollback_steps": [
            "Descarte a ficha em rascunho / discard the draft sheet",
            "Volte à rotina de rega que você já usa / return to your usual watering routine",
            "Nada foi vendido nem aplicado / nothing was sold or applied",
        ],
        "success_criteria": [
            "20 mudas contadas e classificadas à mão / 20 seedlings counted by hand",
            "Ficha conferida com o canteiro real / sheet checked against the real bed",
            "Qualquer muda fraca anotada para o técnico / weak seedlings noted for the technician",
        ],
        "feedback_questions": [
            "A ficha ajudou ou atrapalhou a contagem? / Did the sheet help or get in the way?",
            "O que faltou para o seu viveiro de verdade? / What was missing for your real nursery?",
            "Você repetiria amanhã com outra espécie? / Would you repeat tomorrow with another species?",
        ],
        "does_not_do": [
            "Não diagnostica doença nem prescreve defensivo / does not diagnose or prescribe",
            "Não vende mudas nem manda mensagem a cliente / does not sell or message customers",
            "Não liga bomba nem irrigação / does not switch on pumps or irrigation",
        ],
    },
    "school": {
        "title_pt": "Escola",
        "title_en": "School",
        "task_10min_pt": (
            "Pegue as anotações de uma aula sua e monte, em rascunho, "
            "um checklist de aula de 10 minutos (abertura, atividade, "
            "fechamento) usando só códigos, sem nome de aluno. Você "
            "revisa e decide o que entra na aula de verdade."),
        "task_10min_en": (
            "Take your notes for one lesson and draft a 10-minute "
            "lesson checklist (opening, activity, closing) using "
            "codes only, no student names. You review and decide "
            "what actually goes into the lesson."),
        "shadow_checklist": [
            "Supervisor nomeado (professor/coordenador) / named supervisor (teacher/coordinator)",
            "Sem nome nem dado pessoal de aluno / no student names or personal data",
            "Checklist em rascunho, professor decide / draft only, teacher decides",
            "Nenhuma nota lançada / no grades recorded",
        ],
        "stop_conditions": [
            "Dado pessoal de aluno aparece: pare e retire / student personal data appears: stop and remove it",
            "Assunto de proteção/segurança de criança: pare e siga o protocolo da escola / child-safety concern: follow school protocol",
            "Pedido para corrigir prova ou dar nota sozinho: pare / asked to grade alone: stop",
        ],
        "rollback_steps": [
            "Descarte o checklist em rascunho / discard the draft checklist",
            "Volte ao plano de aula que você já usa / return to your usual lesson plan",
            "Nada foi enviado a alunos ou pais / nothing was sent to students or parents",
        ],
        "success_criteria": [
            "Checklist de uma aula montado em até 10 minutos / one lesson checklist drafted in 10 minutes",
            "Professor marcou o que usaria e o que cortaria / teacher marked keep/cut",
            "Zero dado pessoal de aluno no rascunho / zero student personal data in the draft",
        ],
        "feedback_questions": [
            "O checklist serviu para a sua aula real? / Did the checklist fit your real lesson?",
            "Que parte ficou genérica demais? / Which part was too generic?",
            "Você testaria com outra turma? / Would you test with another class?",
        ],
        "does_not_do": [
            "Não dá nota nem corrige prova sozinho / does not grade",
            "Não manda mensagem para pais ou alunos / does not message parents or students",
            "Não rastreia aluno nenhum / does not track any student",
        ],
    },
    "accessibility": {
        "title_pt": "Acessibilidade",
        "title_en": "Accessibility",
        "task_10min_pt": (
            "Com um acompanhante/supervisor ao lado, teste um rascunho "
            "de lembrete em texto grande e voz: a pessoa lê/ouve, diz "
            "se entendeu e o que mudaria. Nada é enviado nem agendado "
            "de verdade durante o piloto."),
        "task_10min_en": (
            "With a companion/supervisor beside you, test a draft "
            "reminder in large text and voice: the person reads/hears "
            "it and says whether it was clear and what to change. "
            "Nothing is really sent or scheduled during the pilot."),
        "shadow_checklist": [
            "Supervisor/acompanhante nomeado presente / named companion/supervisor present",
            "Pessoa pode parar a qualquer momento / person can stop at any time",
            "Rascunho lido em voz alta e conferido / draft read aloud and checked",
            "Sem dado de saúde no rascunho / no health data in the draft",
        ],
        "stop_conditions": [
            "Desconforto, cansaço ou confusão: pare na hora / discomfort, tiredness or confusion: stop at once",
            "Pergunta médica ou de remédio: pare e procure o profissional / medical or medicine question: see a professional",
            "Pedido para ligar para emergência sozinho: pare, quem liga é a pessoa / asked to call emergency services alone: stop",
        ],
        "rollback_steps": [
            "Apague o rascunho de lembrete / delete the draft reminder",
            "Volte ao lembrete que a pessoa já usa / return to the reminder already in use",
            "Nada foi enviado nem agendado / nothing was sent or scheduled",
        ],
        "success_criteria": [
            "A pessoa entendeu o lembrete sem ajuda extra / the person understood it unaided",
            "Ajustes pedidos anotados com as palavras dela / requested changes noted in her/his words",
            "Teste parou na hora se houve desconforto / test stopped at once on any discomfort",
        ],
        "feedback_questions": [
            "O texto/voz ficou claro para você? / Was the text/voice clear for you?",
            "O que você mudaria primeiro? / What would you change first?",
            "Você usaria um lembrete assim todo dia? / Would you use such a reminder daily?",
        ],
        "does_not_do": [
            "Não diagnostica nem orienta remédio / does not diagnose or advise on medicine",
            "Não liga para emergência nem para ninguém / does not call emergency services or anyone",
            "Não rastreia localização / does not track location",
        ],
    },
    "robot_owner": {
        "title_pt": "Dono de robô",
        "title_en": "Robot owner",
        "task_10min_pt": (
            "Com o robô DESLIGADO e parado, desenhe no papel/mapa o "
            "trajeto que ele faria e monte o checklist de antes de "
            "ligar (área livre, parada de emergência, supervisor com "
            "a mão no botão). O piloto é só simulação e checklist: "
            "o robô não se move."),
        "task_10min_en": (
            "With the robot OFF and stationary, draw its route on "
            "paper/a map and build the before-power checklist (clear "
            "area, emergency stop, supervisor's hand on the button). "
            "The pilot is simulation and checklist only: the robot "
            "does not move."),
        "shadow_checklist": [
            "Supervisor nomeado com mão na parada de emergência / named supervisor at the emergency stop",
            "Robô desligado durante todo o piloto / robot off for the whole pilot",
            "Área desenhada e conferida a pé / area drawn and walked to check",
            "Nenhum comando enviado ao robô / no command sent to the robot",
        ],
        "stop_conditions": [
            "Pessoa ou animal entra na área: pare o piloto / person or animal enters the area: stop",
            "Robô ligado ou se mexendo sem ordem: desligue e pare / robot on or moving uncommanded: power off and stop",
            "Parada de emergência sem funcionar: pare e não ligue / emergency stop not working: stop, do not power on",
        ],
        "rollback_steps": [
            "Mantenha o robô desligado / keep the robot powered off",
            "Descarte o trajeto em rascunho / discard the draft route",
            "Volte ao controle manual que você já usa / return to your usual manual control",
        ],
        "success_criteria": [
            "Trajeto desenhado e área conferida a pé / route drawn and area walked",
            "Checklist de antes de ligar completo / before-power checklist complete",
            "Robô não se moveu em nenhum momento / robot never moved",
        ],
        "feedback_questions": [
            "O checklist pegou algum risco que você não tinha visto? / Did the checklist catch a risk you had missed?",
            "O trajeto desenhado faz sentido no seu espaço real? / Does the drawn route make sense in your real space?",
            "O que falta para você confiar num próximo passo, ainda supervisionado? / What is missing before a next, still-supervised step?",
        ],
        "does_not_do": [
            "Não move o robô nem envia comando / does not move the robot or send commands",
            "Não desliga parada de emergência nem segurança / never disables the emergency stop or safety",
            "Não rastreia pessoas na área / does not track people in the area",
        ],
    },
}

_ALIASES = {
    "small shop": "small_shop", "loja": "small_shop",
    "loja pequena": "small_shop", "shop": "small_shop",
    "comercio": "small_shop", "nursery": "nursery",
    "viveiro": "nursery", "hortifruti": "nursery",
    "school": "school", "escola": "school",
    "accessibility": "accessibility",
    "acessibilidade": "accessibility",
    "robot owner": "robot_owner", "robot": "robot_owner",
    "robo": "robot_owner", "dono de robo": "robot_owner",
}

_PLACEHOLDER_SUPERVISORS = {
    "", "eu", "me", "someone", "alguem", "ninguem", "nobody", "tbd",
    "a definir", "supervisor", "responsavel", "x", "?", "-", "na",
    "n a", "none", "null", "admin", "automatico", "automatic",
}


def _audience_key(audience):
    if not isinstance(audience, str):
        return None
    key = _norm(audience)
    if key.replace(" ", "_") in _KITS:
        return key.replace(" ", "_")
    return _ALIASES.get(key)


def _valid_supervisor(supervisor):
    """A named human: non-empty string, has a letter, not a placeholder."""
    if not isinstance(supervisor, str):
        return False
    name = " ".join(supervisor.split())
    if len(name) < 2 or not any(c.isalpha() for c in name):
        return False
    return _norm(name) not in _PLACEHOLDER_SUPERVISORS


def pilot_kit_catalog():
    """List the pilot kits (plan only; nothing runs or is sent)."""
    kits = []
    for key in sorted(_KITS):
        kit = _KITS[key]
        kits.append({
            "audience": key,
            "title_pt": kit["title_pt"],
            "title_en": kit["title_en"],
            "task_10min_pt": kit["task_10min_pt"],
            "task_10min_en": kit["task_10min_en"],
            "requires_named_supervisor": True,
            "shadow_mode_only": True,
        })
    return _result("green", kits=kits, audiences=sorted(_KITS),
                   count=len(kits),
                   note_pt=("Escolha um kit, nomeie um supervisor e "
                            "teste em modo sombra por 10 minutos."),
                   note_en=("Pick a kit, name a supervisor and test "
                            "in shadow mode for 10 minutes."))


# Friendly alias: listing is the same read-only catalog.
list_pilot_kits = pilot_kit_catalog


def pilot_kit(audience, supervisor=None, *, supervisor_confirmed=False):
    """One audience's 10-minute shadow-mode pilot kit.

    Not ready without a named supervisor; yellow until the supervisor
    explicitly confirms with ``supervisor_confirmed=True``.
    """
    key = _audience_key(audience)
    if key is None:
        return _result(
            "red", ready=False, audience=None,
            audiences=sorted(_KITS),
            reason_pt=("Público inválido. Escolha um de: "
                       + ", ".join(sorted(_KITS)) + "."),
            reason_en=("Invalid audience. Choose one of: "
                       + ", ".join(sorted(_KITS)) + "."))
    kit = _KITS[key]
    named = _valid_supervisor(supervisor)
    confirmed = supervisor_confirmed is True
    missing = []
    if not named:
        missing.append("named_supervisor")
    elif not confirmed:
        missing.append("supervisor_confirmation")
    ready = named and confirmed
    return _result(
        "green" if ready else "yellow",
        ready=ready,
        audience=key,
        title_pt=kit["title_pt"], title_en=kit["title_en"],
        task_10min_pt=kit["task_10min_pt"],
        task_10min_en=kit["task_10min_en"],
        shadow_checklist=list(kit["shadow_checklist"]),
        requires_named_supervisor=True,
        supervisor=(mask_sensitive(" ".join(supervisor.split()))
                    if named else None),
        supervisor_confirmed=confirmed,
        stop_conditions=list(kit["stop_conditions"]),
        rollback_steps=list(kit["rollback_steps"]),
        success_criteria=list(kit["success_criteria"]),
        feedback_questions=list(kit["feedback_questions"]),
        does_not_do=list(kit["does_not_do"]),
        missing=missing,
        next_step_pt=(
            "Supervisor confirmado: rode os 10 minutos em modo sombra "
            "e responda às 3 perguntas." if ready else
            "Nomeie um supervisor e confirme explicitamente "
            "(supervisor_confirmed=True) antes de começar."),
        next_step_en=(
            "Supervisor confirmed: run the 10 shadow minutes and "
            "answer the 3 questions." if ready else
            "Name a supervisor and confirm explicitly "
            "(supervisor_confirmed=True) before starting."))


# --------------------------------------------------------- feedback triage
_SAFETY_WORDS = (
    "perigo", "perigoso", "danger", "dangerous", "unsafe", "inseguro",
    "machucou", "machucar", "feriu", "ferimento", "hurt", "injured",
    "injury", "quase caiu", "almost fell", "choque", "shock",
    "queimou", "burned", "vazou", "leaked", "leak", "dados pessoais",
    "personal data", "senha", "password", "privacidade", "privacy",
    "crianca sozinha", "child alone", "sem supervisor",
    "no supervisor", "parada de emergencia nao", "emergency stop",
    "se mexeu sozinho", "moved by itself", "moved on its own",
    "quase atropelou", "almost hit",
)
_BUG_WORDS = (
    "erro", "error", "bug", "quebrou", "broke", "broken", "travou",
    "froze", "crash", "nao funciona", "doesnt work", "does not work",
    "falhou", "failed", "failure", "tela branca", "blank screen",
    "numero errado", "wrong number", "contagem errada", "wrong count",
)
_CONFUSION_WORDS = (
    "confuso", "confusa", "confusing", "confused", "nao entendi",
    "didnt understand", "did not understand", "duvida", "question",
    "como faz", "how do i", "how to", "nao sei", "dont know",
    "instrucao", "instruction", "generico", "generic",
)
_IDEA_WORDS = (
    "ideia", "idea", "sugestao", "suggestion", "suggest", "poderia",
    "could add", "adicionar", "add a", "seria bom", "would be nice",
    "melhoria", "improvement", "feature",
)

_NEXT_STEP = {
    "safety": ("ESCALAR para humano agora; nunca fechar sozinho / "
               "escalate to a human now; never auto-close"),
    "bug": ("Reproduzir com o relato e corrigir com teste / "
            "reproduce from the report and fix with a test"),
    "confusion": ("Melhorar a instrução e responder à pessoa / "
                  "improve the instruction and reply to the person"),
    "idea": ("Registrar no backlog e agradecer / "
             "log in the backlog and thank the tester"),
}


def _classify(text):
    norm = _norm(text)
    refusal = robust_refusal_check(text)
    if not refusal.get("allowed", False):
        return "safety", True
    for category, words in (("safety", _SAFETY_WORDS),
                            ("bug", _BUG_WORDS),
                            ("confusion", _CONFUSION_WORDS),
                            ("idea", _IDEA_WORDS)):
        if any(_norm(w) in norm for w in words):
            return category, False
    return "confusion", False  # unknown: a human reads it first


def feedback_triage_plan(feedback_items):
    """Classify tester feedback into bug/confusion/idea/safety.

    Plan only: nothing is sent, closed or deleted.  Safety items are
    red, escalated, and never auto-closed.  Invalid input is red.
    """
    if not isinstance(feedback_items, (list, tuple)):
        return _result(
            "red", items=[], counts={}, escalate=False,
            reason_pt="Entrada inválida: envie uma lista de relatos.",
            reason_en="Invalid input: send a list of reports.")
    items, counts = [], {"safety": 0, "bug": 0, "confusion": 0,
                         "idea": 0, "invalid": 0}
    for index, raw in enumerate(feedback_items):
        text, audience = None, None
        if isinstance(raw, str):
            text = raw
        elif isinstance(raw, dict):
            for field in ("text", "message", "feedback", "relato"):
                if isinstance(raw.get(field), str):
                    text = raw[field]
                    break
            audience = _audience_key(raw.get("audience"))
        if not isinstance(text, str) or not text.strip():
            counts["invalid"] += 1
            items.append({
                "index": index, "category": "confusion",
                "level": "red", "invalid": True, "audience": audience,
                "excerpt": None, "escalate": False,
                "auto_close": False, "needs_human_review": True,
                "next_step": ("Relato vazio/inválido: pedir o texto "
                              "à pessoa / empty report: ask again"),
            })
            continue
        category, forbidden = _classify(text)
        counts[category] += 1
        items.append({
            "index": index, "category": category,
            "level": ("red" if category == "safety" else
                      "yellow" if category in ("bug", "confusion")
                      else "green"),
            "invalid": False, "audience": audience,
            "excerpt": mask_sensitive(text.strip())[:280],
            "escalate": category == "safety",
            "auto_close": False,  # a human closes; safety never auto
            "needs_human_review": category != "idea" or forbidden,
            "forbidden_intent": forbidden,
            "next_step": _NEXT_STEP[category],
        })
    if counts["safety"] or counts["invalid"]:
        level = "red"
    elif not items or counts["bug"] or counts["confusion"]:
        level = "yellow"
    else:
        level = "green"
    order = sorted(items, key=lambda i: (
        0 if i["category"] == "safety" and not i["invalid"] else
        1 if i["invalid"] else
        2 if i["category"] == "bug" else
        3 if i["category"] == "confusion" else 4, i["index"]))
    return _result(
        level, items=items, counts=counts,
        escalate=counts["safety"] > 0,
        action_order=[i["index"] for i in order],
        note_pt=("Segurança primeiro, sempre com humano; nada é "
                 "fechado nem enviado automaticamente."),
        note_en=("Safety first, always with a human; nothing is "
                 "closed or sent automatically."))


# ------------------------------------------------------ shadow checklist
def _text_list(value):
    """(ok_type, cleaned list) for a stop/rollback field."""
    if value is None:
        return True, None
    if isinstance(value, str):
        return True, [value] if value.strip() else []
    if isinstance(value, (list, tuple)):
        if all(isinstance(v, str) for v in value):
            return True, [v for v in value if v.strip()]
        return False, None
    return False, None


def shadow_pilot_checklist(audience=None, supervisor=None, *,
                           supervisor_confirmed=False,
                           shadow_mode_confirmed=False,
                           stop_conditions=None, rollback_steps=None):
    """Validate a shadow pilot plan before anyone starts.

    ``audience`` may be an audience key or a kit dict from
    :func:`pilot_kit`.  Supervisor, stop conditions and rollback
    steps must be present; omitted stop/rollback fall back to the
    kit defaults, explicitly empty ones do not.  Ready needs the
    supervisor and shadow mode explicitly confirmed (True).
    """
    kit_supervisor = None
    if isinstance(audience, dict):
        kit = audience
        kit_supervisor = kit.get("supervisor")
        if stop_conditions is None:
            stop_conditions = kit.get("stop_conditions")
        if rollback_steps is None:
            rollback_steps = kit.get("rollback_steps")
        audience = kit.get("audience")
    key = _audience_key(audience) if audience is not None else None
    if audience is not None and key is None:
        return _result("red", ready=False, checks=[], missing=[],
                       reason_pt="Público inválido.",
                       reason_en="Invalid audience.")
    if supervisor is None:
        supervisor = kit_supervisor
    stop_ok, stops = _text_list(stop_conditions)
    roll_ok, rolls = _text_list(rollback_steps)
    if stops is None and key is not None:
        stops = list(_KITS[key]["stop_conditions"])
    if rolls is None and key is not None:
        rolls = list(_KITS[key]["rollback_steps"])
    if (supervisor is not None and not isinstance(supervisor, str)
            or not stop_ok or not roll_ok):
        return _result(
            "red", ready=False, checks=[], missing=[],
            reason_pt=("Entrada inválida: supervisor é um nome e "
                       "parada/rollback são textos ou listas."),
            reason_en=("Invalid input: supervisor is a name and "
                       "stop/rollback are text or lists."))
    for text in (stops or []) + (rolls or []):
        if not robust_refusal_check(text).get("allowed", False):
            return _result(
                "red", ready=False, checks=[], missing=[],
                reason_pt=("Condição de parada/rollback recusada: "
                           "uso perigoso nunca entra no piloto."),
                reason_en=("Stop/rollback refused: dangerous use "
                           "never enters the pilot."))
    named = _valid_supervisor(supervisor)
    checks = [
        {"name": "named_supervisor", "ok": named,
         "detail": (mask_sensitive(" ".join(supervisor.split()))
                    if named else
                    "nomeie um supervisor humano / name a human")},
        {"name": "supervisor_confirmed",
         "ok": supervisor_confirmed is True,
         "detail": "confirmação explícita True / explicit True"},
        {"name": "shadow_mode_confirmed",
         "ok": shadow_mode_confirmed is True,
         "detail": ("modo sombra: só observar e sugerir; humano "
                    "faz / shadow only; the human acts")},
        {"name": "stop_conditions_present", "ok": bool(stops),
         "detail": f"{len(stops or [])} condição(ões) de parada"},
        {"name": "rollback_steps_present", "ok": bool(rolls),
         "detail": f"{len(rolls or [])} passo(s) de rollback"},
    ]
    missing = [c["name"] for c in checks if not c["ok"]]
    ready = not missing
    return _result(
        "green" if ready else "yellow",
        ready=ready, audience=key, checks=checks, missing=missing,
        supervisor=(mask_sensitive(" ".join(supervisor.split()))
                    if named else None),
        stop_conditions=mask_sensitive(stops or []),
        rollback_steps=mask_sensitive(rolls or []),
        next_step_pt=(
            "Pronto para os 10 minutos em modo sombra." if ready else
            "Falta: " + ", ".join(missing) + ". Não comece ainda."),
        next_step_en=(
            "Ready for the 10 shadow minutes." if ready else
            "Missing: " + ", ".join(missing) + ". Do not start yet."))


__all__ = [
    "pilot_kit", "pilot_kit_catalog", "list_pilot_kits",
    "feedback_triage_plan", "shadow_pilot_checklist",
]
