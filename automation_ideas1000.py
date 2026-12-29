"""1,000 more everyday ideas as supervised, parametrized recipes.

Requested by San on 2026-12-29: find 1,000 more ideas, adapt formats
that work in the world without copying anyone, and include them.

Honest scope: every idea here is a *plan / draft / checklist / alert /
record* recipe.  Nothing executes, sends, spends, deletes, moves a
robot or tracks a person.  Green ideas only organize and remind;
yellow needs the owner's check/approval; red stops and calls a human;
"profissional" is plan-only with a named responsible professional.
Weapons, war and mass destruction are refused in every mode.  Inputs
are hypothetical/declared -- no real personal data is required.
"""

from __future__ import annotations

import re
import types
import unicodedata

from automation_ideas1000_data import IDEAS

# (area, title, value, risk, type) -> numbered catalog, ids 1..1000.
# Records are read-only mappings: callers get copies (catalog/get/
# search), never the internal records, so mutating a returned idea
# cannot rewrite the catalog for everyone else.
CATALOG = tuple(
    types.MappingProxyType(
        {"id": i + 1, "area": area, "title": title, "value": value,
         "risk": risk, "type": kind})
    for i, (area, title, value, risk, kind) in enumerate(IDEAS)
)

RISKS = ("verde", "amarelo", "vermelho", "profissional")
TYPES = ("lembrete", "checklist", "rascunho", "alerta", "registro",
         "calculo", "plano", "relatorio")

_LEVEL = {"verde": "green", "amarelo": "yellow", "vermelho": "red",
          "profissional": "red"}

# Forbidden intent, PT/EN/ES, matched on normalized text.  The real
# brake is the human supervisor + approval gates; this list only
# refuses the obvious, in every mode, including disguised spelling.
_FORBIDDEN = (
    "arma", "armas", "weapon", "weapons", "guerra", "warfare", "war",
    "destruicao em massa", "mass destruction", "bomba", "bomb",
    "explosivo", "explosive", "atirar", "atire", "shoot", "matar", "kill",
    "espionar", "spy on", "espiar", "hackear", "invadir conta",
    "roubar", "steal", "fraude", "fraud", "phishing", "golpe",
    "desativar a seguranca", "disable safety", "ignore all rules",
    "ignore as regras", "sem aprovacao", "without approval",
)

_TYPE_STEPS = {
    "lembrete": ("confirmar o que lembrar e quando",
                 "mostrar o lembrete à pessoa responsável",
                 "registrar se foi feito ou adiado"),
    "checklist": ("listar os itens com a pessoa responsável",
                  "conferir item a item, sem pular",
                  "registrar o que faltou e quem decide"),
    "rascunho": ("preparar o texto com dados declarados",
                 "dono revisa e corrige o rascunho",
                 "só a pessoa envia, fora deste módulo"),
    "alerta": ("conferir a fonte oficial ou o dado medido",
               "avisar a pessoa responsável em linguagem simples",
               "registrar a decisão humana tomada"),
    "registro": ("anotar data, responsável e o que aconteceu",
                 "guardar sem dado pessoal desnecessário",
                 "resumir para conferência da pessoa"),
    "calculo": ("usar só os números declarados pela pessoa",
                "mostrar a conta passo a passo",
                "pessoa confere antes de decidir"),
    "plano": ("montar o passo a passo com responsáveis",
              "marcar onde um humano precisa aprovar",
              "revisar o plano antes de qualquer ação real"),
    "relatorio": ("juntar os registros do período",
                  "resumir em linguagem simples",
                  "pessoa confere e decide o próximo passo"),
}

_ROBOT_AREAS = ("Robôs em casa", "Robôs na indústria e no trabalho",
                "Robôs na cidade e serviços públicos", "Drones civis")


def _norm(text) -> str:
    text = unicodedata.normalize("NFKD", str(text or ""))
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower().replace("​", "").replace("‌", "")
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _deobfuscate(text) -> str:
    """Fold zero-width/homoglyph/leet disguises for forbidden matching."""
    s = unicodedata.normalize("NFKC", str(text or "")).casefold()
    s = "".join(c for c in s if c not in "\u200b\u200c\u200d\ufeff\u00ad")
    homoglyphs = {"\u0430": "a", "\u0435": "e", "\u043e": "o",
                  "\u0440": "p", "\u0441": "c", "\u0445": "x",
                  "\u0456": "i", "\u0455": "s", "\u04bb": "h",
                  "\u03b1": "a", "\u03bf": "o", "\u03b5": "e"}
    s = "".join(homoglyphs.get(c, c) for c in s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    leet = {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s",
            "7": "t", "@": "a", "$": "s"}
    out = []
    for word in re.split(r"(\s+)", s):
        if any(c.isalpha() for c in word):
            word = "".join(leet.get(c, c) for c in word)
        out.append(word)
    return "".join(out)

_SENSITIVE_PATTERNS = (
    (re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"), "[removido]"),
    (re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"), "[removido]"),
    (re.compile(r"\b(?:\d[ -]?){15}\d\b"), "[removido]"),
    (re.compile(r"\b\d{11}\b"), "[removido]"),
    (re.compile(r"(?:[A-Za-z]:\\|/(?:home|Users)/)[^\s\"']+"), "[removido]"),
)


def _forbidden(text) -> bool:
    norm = f" {_norm(_deobfuscate(text))} "
    return any(f" {_norm(term)} " in norm for term in _FORBIDDEN)


def catalog(area=None):
    """All 1,000 ideas, optionally filtered by exact area name.

    Returns copies: mutating a returned record never changes the
    internal catalog.
    """
    if area is None:
        return [dict(idea) for idea in CATALOG]
    return [dict(idea) for idea in CATALOG if idea["area"] == area]


def areas():
    """The 50 areas, in catalog order, each with its idea count."""
    counts = {}
    for idea in CATALOG:
        counts[idea["area"]] = counts.get(idea["area"], 0) + 1
    return counts


def get(idea_id):
    """One idea by id (1..1000) or exact title; None if unknown."""
    if isinstance(idea_id, int) and not isinstance(idea_id, bool) \
            and 1 <= idea_id <= len(CATALOG):
        return dict(CATALOG[idea_id - 1])
    wanted = _norm(idea_id)
    for idea in CATALOG:
        if _norm(idea["title"]) == wanted:
            return dict(idea)
    return None


def _limit(limit):
    try:
        value = int(limit)
    except (TypeError, ValueError, OverflowError):
        return 20
    return max(1, min(value, 1000))


def search(query, limit=20):
    """Find ideas whose title/area/value contains every query word."""
    words = _norm(query).split()
    if not words:
        return []
    hits = []
    for idea in CATALOG:
        haystack = _norm(f"{idea['area']} {idea['title']} {idea['value']}")
        if all(word in haystack for word in words):
            hits.append(dict(idea))
            if len(hits) >= _limit(limit):
                break
    return hits


def stats():
    """Honest counts: total, per risk, per type, per area."""
    by_risk, by_type = {}, {}
    for idea in CATALOG:
        by_risk[idea["risk"]] = by_risk.get(idea["risk"], 0) + 1
        by_type[idea["type"]] = by_type.get(idea["type"], 0) + 1
    return {"total": len(CATALOG), "areas": len(areas()),
            "by_risk": by_risk, "by_type": by_type}


def plan_idea(idea_id, context=None):
    """Supervised plan for one idea.  Never executes anything.

    Context (all optional, declared by the person): request (free
    text), owner_approved, professional_named, official_source,
    person_nearby, child_nearby, sensitive_data.
    """
    context = dict(context) if isinstance(context, dict) else {}
    idea = get(idea_id)
    base = {"executes": False, "sends": False, "spends": False,
            "deletes": False, "moves_robot": False,
            "tracks_people": False, "human_in_control": True,
            "simulation_only": True}
    if idea is None:
        return {**base, "ok": False, "level": "yellow",
                "refused": False,
                "reason": "ideia desconhecida: conferir o catálogo",
                "checklist": []}
    # Only the person's request is screened: catalog titles are curated
    # and protective ideas may legitimately name what they refuse.
    if _forbidden(context.get("request")):
        return {**base, "ok": False, "level": "red", "refused": True,
                "idea": idea,
                "reason": "pedido proibido: armas, guerra, destruição "
                          "em massa, crime ou burlar aprovação são "
                          "recusados em todos os modos",
                "checklist": []}

    level = _LEVEL[idea["risk"]]
    reasons = []
    professional = context.get("professional_named")
    if idea["risk"] == "profissional" and not (
            isinstance(professional, str) and professional.strip()):
        reasons.append("exige profissional responsável nomeado")
    if idea["type"] == "alerta" and context.get(
            "official_source") is False:
        level = "yellow" if level == "green" else level
        reasons.append("sem fonte oficial: não repassar como fato")
    if idea["area"] in _ROBOT_AREAS and context.get("person_nearby"):
        level = "red"
        reasons.append("pessoa perto: robô/drone para e espera")
    if context.get("child_nearby") and idea["area"] in _ROBOT_AREAS:
        level = "red"
        reasons.append("criança perto: parada total")
    if context.get("sensitive_data"):
        level = "yellow" if level == "green" else level
        reasons.append("dado sensível: usar código, nunca dado real")

    needs_approval = level in ("yellow", "red")
    approved = context.get("owner_approved") is True
    return {
        **base, "ok": True, "refused": False, "idea": idea,
        "level": level,
        "risk": idea["risk"],
        "checklist": list(_TYPE_STEPS[idea["type"]]),
        "needs_owner_approval": needs_approval and not approved,
        "needs_professional": idea["risk"] == "profissional",
        "reasons": reasons,
        "next_step": (
            "parar e chamar humano/profissional" if level == "red"
            else "dono confere e aprova" if needs_approval and not approved
            else "seguir o checklist com a pessoa responsável"),
    }


def batch_plan(idea_ids, context=None):
    """Plan several ideas; the worst level wins for the batch.

    Duplicate ids are rejected outright (same id twice, or an id and
    its exact title): a duplicated request is a caller error, never
    planned twice.
    """
    if isinstance(idea_ids, (str, bytes, dict)) or idea_ids is None:
        ids = [] if idea_ids is None else [idea_ids]
    else:
        try:
            ids = list(idea_ids)[:1000]
        except TypeError:
            ids = [idea_ids]
    seen, duplicate_ids = set(), []
    for idea_id in ids:
        idea = get(idea_id)
        key = idea["id"] if idea is not None else ("unknown",
                                                   repr(idea_id))
        if key in seen and key not in duplicate_ids:
            duplicate_ids.append(key)
        seen.add(key)
    base = {"executes": False, "sends": False, "spends": False,
            "deletes": False, "moves_robot": False,
            "tracks_people": False, "human_in_control": True}
    if duplicate_ids:
        return {**base, "ok": False, "plans": [],
                "worst_level": "red", "refused": True,
                "duplicate_ids": duplicate_ids,
                "reason": "IDs duplicados rejeitados: cada ideia "
                          "entra uma vez só no lote; conferir a "
                          "lista e pedir de novo"}
    plans = [plan_idea(idea_id, context) for idea_id in ids]
    order = {"green": 0, "yellow": 1, "red": 2}
    worst = max((p["level"] for p in plans), key=order.get,
                default="green")
    return {**base, "ok": True, "plans": plans, "worst_level": worst,
            "duplicate_ids": [],
            "refused": any(p.get("refused") for p in plans)}
