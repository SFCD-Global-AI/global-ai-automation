"""800 more everyday ideas in 40 new areas (2026-12-29).

Continuation of automation_ideas_next (ids 1541-2340): tourism,
amateur sports, construction trades, beauty, food services, elderly
care at home, children, rural and urban life, debt planning,
documents/citizenship, NGOs, faith-community neutral logistics,
community events, transport, couriers, small industry, neighborhood
commerce, domestic services, family farming, accessibility in
services, mental-health routines, home emergencies, extreme weather,
animal shelters, gardening/composting, home energy and water, digital
safety for families, studies, service/hospital robots and civil
drones (simulation), city upkeep, schools, universities, digital
small business, remote work, moving/freight and bereavement/inventory
planning (never legal advice).

Honest scope: plan / draft / checklist / alert / record only.
Nothing executes, sends, spends, deletes, moves a robot or tracks a
person.  Green organizes and reminds; yellow needs the owner's
check/approval; red stops and calls a human; "profissional" is
plan-only with a named responsible professional.  Weapons, war and
mass destruction are refused in every mode.  Inputs are
hypothetical/declared -- no real personal data is required, and
sensitive data must be replaced by codes.
"""

from __future__ import annotations

import types

from automation_ideas1000 import _LEVEL, _TYPE_STEPS, _forbidden, _norm
from automation_ideas_more_data import IDEAS_MORE

FIRST_ID = 1541

CATALOG = tuple(
    types.MappingProxyType(
        {"id": FIRST_ID + i, "area": area, "title": title,
         "value": value, "risk": risk, "type": kind})
    for i, (area, title, value, risk, kind) in enumerate(IDEAS_MORE)
)

_ROBOT_AREAS = ("Robôs de serviço em lojas e escritórios",
                "Robôs em hospitais: logística supervisionada",
                "Drones civis: inspeção e mapeamento autorizado")

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "human_in_control": True,
         "simulation_only": True}


def catalog(area=None):
    """All 800 ideas, optionally filtered by exact area name.

    Returns copies: mutating a returned record never changes the
    internal catalog.
    """
    if area is None:
        return [dict(idea) for idea in CATALOG]
    return [dict(idea) for idea in CATALOG if idea["area"] == area]


def areas():
    """The 40 new areas, in catalog order, each with its count."""
    counts = {}
    for idea in CATALOG:
        counts[idea["area"]] = counts.get(idea["area"], 0) + 1
    return counts


def get(idea_id):
    """One idea by id (1541..2340) or exact title; None if unknown."""
    if isinstance(idea_id, int) and not isinstance(idea_id, bool) \
            and FIRST_ID <= idea_id < FIRST_ID + len(CATALOG):
        return dict(CATALOG[idea_id - FIRST_ID])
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
    return max(1, min(value, len(CATALOG)))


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
            "first_id": FIRST_ID,
            "last_id": FIRST_ID + len(CATALOG) - 1,
            "by_risk": by_risk, "by_type": by_type}


def plan_idea(idea_id, context=None):
    """Supervised plan for one idea.  Never executes anything.

    Context (all optional, declared by the person): request (free
    text), owner_approved, professional_named, official_source,
    person_nearby, child_nearby, sensitive_data.
    """
    context = dict(context) if isinstance(context, dict) else {}
    idea = get(idea_id)
    if idea is None:
        return {**_BASE, "ok": False, "level": "yellow",
                "refused": False,
                "reason": "ideia desconhecida: conferir o catálogo",
                "checklist": []}
    if _forbidden(context.get("request")):
        return {**_BASE, "ok": False, "level": "red", "refused": True,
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
        reasons.append("pessoa perto: robô para e espera")
    if context.get("child_nearby") and idea["area"] in _ROBOT_AREAS:
        level = "red"
        reasons.append("criança perto: parada total")
    if context.get("sensitive_data"):
        level = "yellow" if level == "green" else level
        reasons.append("dado sensível: usar código, nunca dado real")

    needs_approval = level in ("yellow", "red")
    approved = context.get("owner_approved") is True
    return {
        **_BASE, "ok": True, "refused": False, "idea": idea,
        "level": level,
        "risk": idea["risk"],
        "checklist": list(_TYPE_STEPS[idea["type"]]),
        "needs_owner_approval": needs_approval and not approved,
        "needs_professional": idea["risk"] == "profissional",
        "stopped_for_person": level == "red" and any(
            "perto" in r for r in reasons),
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
            ids = list(idea_ids)[:len(CATALOG)]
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
    if duplicate_ids:
        return {**_BASE, "ok": False, "plans": [],
                "worst_level": "red", "refused": True,
                "duplicate_ids": duplicate_ids,
                "reason": "IDs duplicados rejeitados: cada ideia "
                          "entra uma vez só no lote; conferir a "
                          "lista e pedir de novo"}
    plans = [plan_idea(idea_id, context) for idea_id in ids]
    order = {"green": 0, "yellow": 1, "red": 2}
    worst = max((p["level"] for p in plans), key=order.get,
                default="green")
    return {**_BASE, "ok": True, "plans": plans, "worst_level": worst,
            "duplicate_ids": [],
            "refused": any(p.get("refused") for p in plans)}


def all_ideas():
    """Every idea across the three catalogs (100 + 1,000 + 540 + 800).

    The first 100 live as specific functions, so the searchable
    catalogs are ids 1-1000, 1001-1540 and 1541-2340: 2,340 records
    plus the 100 specific ones = 2,440 ideas in total.
    """
    import automation_ideas1000 as _first
    import automation_ideas_next as _next
    return _first.catalog() + _next.catalog() + catalog()


def search_all(query, limit=20):
    """Search all 2,340 catalogued ideas at once (demo/tester aid)."""
    words = _norm(query).split()
    if not words:
        return []
    hits = []
    for idea in all_ideas():
        haystack = _norm(f"{idea['area']} {idea['title']} {idea['value']}")
        if all(word in haystack for word in words):
            hits.append(idea)
            if len(hits) >= max(1, min(int(limit) if str(limit).isdigit()
                                         else 20, 2340)):
                break
    return hits


def total_stats():
    """Honest grand total across every idea round."""
    import automation_ideas1000 as _first
    import automation_ideas_next as _next
    catalogued = len(_first.CATALOG) + len(_next.CATALOG) + len(CATALOG)
    return {"specific_first_100": 100, "catalogued": catalogued,
            "total_ideas": 100 + catalogued,
            "areas_catalogued": len(_first.areas()) + len(_next.areas())
            + len(areas())}
