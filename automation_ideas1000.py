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
import unicodedata

from automation_ideas1000_data import IDEAS

# (area, title, value, risk, type) -> numbered catalog, ids 1..1000.
CATALOG = tuple(
    {"id": i + 1, "area": area, "title": title, "value": value,
     "risk": risk, "type": kind}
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
    "explosivo", "explosive", "atirar", "shoot", "matar", "kill",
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


def _forbidden(text) -> bool:
    norm = f" {_norm(text)} "
    return any(f" {_norm(term)} " in norm for term in _FORBIDDEN)


def catalog(area=None):
    """All 1,000 ideas, optionally filtered by exact area name."""
    if area is None:
        return list(CATALOG)
    return [idea for idea in CATALOG if idea["area"] == area]


def areas():
    """The 50 areas, in catalog order, each with its idea count."""
    counts = {}
    for idea in CATALOG:
        counts[idea["area"]] = counts.get(idea["area"], 0) + 1
    return counts


def get(idea_id):
    """One idea by id (1..1000) or exact title; None if unknown."""
    if isinstance(idea_id, int) and 1 <= idea_id <= len(CATALOG):
        return dict(CATALOG[idea_id - 1])
    wanted = _norm(idea_id)
    for idea in CATALOG:
        if _norm(idea["title"]) == wanted:
            return dict(idea)
    return None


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
            if len(hits) >= max(1, int(limit)):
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
    context = dict(context or {})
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
    if idea["risk"] == "profissional" and not context.get(
            "professional_named"):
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
    approved = bool(context.get("owner_approved"))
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
    """Plan several ideas; the worst level wins for the batch."""
    plans = [plan_idea(idea_id, context) for idea_id in (idea_ids or [])]
    order = {"green": 0, "yellow": 1, "red": 2}
    worst = max((p["level"] for p in plans), key=order.get,
                default="green")
    return {"executes": False, "sends": False, "spends": False,
            "deletes": False, "moves_robot": False,
            "tracks_people": False, "human_in_control": True,
            "plans": plans, "worst_level": worst,
            "refused": any(p.get("refused") for p in plans)}
