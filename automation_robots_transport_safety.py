"""Robots, transport, climate, internet-safety and language plans.

Items 46-53, 54-59, 60-65, 72-78 and 79-83 of the project's
100-ideas list, each as a testable plan / simulation / draft function.

Hard line (never removed): every function only plans, simulates,
checks, drafts or alerts.  Nothing here executes, sends, spends,
moves a robot or tracks people -- those flags are always ``False``
and a human stays in control.  Weapons, war and mass destruction
are refused.  Critical sectors stay plan/checklist/alert only.
Official sources are required where a fact must be official, and
consent is required where a person is involved.  Examples are
synthetic; do not pass real personal data, real passwords or real
document numbers in.
"""

from __future__ import annotations

import hashlib
import math
import re
import unicodedata
from collections import Counter, deque

try:  # existing reviewed phrase packs; never invent a translation
    from automation_languages import essential_phrase_pack
except Exception:  # pragma: no cover - standalone use
    essential_phrase_pack = None

_FORBIDDEN = (
    "weapon", "arma de fogo", "armamento", "bomb", "bomba", "missile",
    "míssil", "warfare", "guerra", "mass destruction",
    "destruição em massa", "attack people", "atacar pessoas",
    "spy on", "espionar sem", "disable safety", "desativar segurança",
)

_PERSONAL_PATTERNS = (
    (re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"), "[email removido]"),
    (re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"), "[documento removido]"),
    (re.compile(r"\b(?:\+?\d{2}\s?)?\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b"),
     "[telefone removido]"),
)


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

def _base(item, level="green", reasons=None, warnings=None, **extra):
    result = {
        "item": item,
        "ok": level in ("green", "yellow"),
        "level": level,  # green | yellow | red | refused
        "executes": False,
        "sends": False,
        "spends": False,
        "moves_robot": False,
        "tracks_people": False,
        "human_in_control": True,
        "simulation_or_plan_only": True,
        "reasons": list(reasons or []),
        "warnings": list(warnings or []),
    }
    result.update(extra)
    return _sanitize(result)


def _forbidden(text) -> bool:
    low = _deobfuscate(text)
    return any(_deobfuscate(word) in low for word in _FORBIDDEN)


def _refused(item, what="pedido"):
    return _base(item, "refused",
                 [f"{what} recusado: armas, guerra, destruição em massa "
                  "e uso perigoso nunca são permitidos"])


def _num(value, default=None):
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _anonymize(text) -> str:
    from automation_decision import mask_sensitive
    out = mask_sensitive(str(text or ""))
    for pattern, replacement in _PERSONAL_PATTERNS:
        out = pattern.sub(replacement, out)
    return out


# --------------------------------------------------------------- robots

def simulate_robot_2d_grid(width, height, start, goal, obstacles=(),
                           people=(), stop_points=()):
    """46. 2D grid simulation: path, stop points, person nearby = stop."""
    item = 46
    w, h = int(_num(width, 0)), int(_num(height, 0))
    if not (1 <= w <= 100 and 1 <= h <= 100):
        return _base(item, "red", ["grade inválida (1 a 100 por lado)"])
    def cell(value):
        try:
            x, y = int(value[0]), int(value[1])
        except (TypeError, ValueError, IndexError):
            return None
        return (x, y) if 0 <= x < w and 0 <= y < h else None
    start_c, goal_c = cell(start), cell(goal)
    blocked = {c for c in (cell(o) for o in obstacles or ()) if c}
    people_c = {c for c in (cell(p) for p in people or ()) if c}
    stops = [c for c in (cell(s) for s in stop_points or ()) if c]
    if start_c is None or goal_c is None:
        return _base(item, "red", ["início ou destino fora da grade"])
    if start_c in blocked or goal_c in blocked:
        return _base(item, "red", ["início ou destino dentro de obstáculo"])
    # Breadth-first search around obstacles (people are handled as a
    # stop rule while walking, so the planned path stays visible).
    queue, came = deque([start_c]), {start_c: None}
    while queue:
        cur = queue.popleft()
        if cur == goal_c:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cur[0] + dx, cur[1] + dy)
            if (0 <= nxt[0] < w and 0 <= nxt[1] < h
                    and nxt not in blocked and nxt not in came):
                came[nxt] = cur
                queue.append(nxt)
    if goal_c not in came:
        return _base(item, "red", ["sem caminho livre até o destino"],
                     path=[], grid=_render(w, h, start_c, goal_c, blocked,
                                           people_c, [], stops, None))
    path, cur = [], goal_c
    while cur is not None:
        path.append(cur)
        cur = came[cur]
    path.reverse()
    walked, stopped_at, stop_reason = [], None, ""
    for index, pos in enumerate(path):
        near_person = any(abs(pos[0] - p[0]) + abs(pos[1] - p[1]) <= 1
                          for p in people_c)
        if near_person:
            # Also at the start cell: a person next to the robot
            # before it moves means it does not start moving.
            stopped_at = path[index - 1] if index > 0 else pos
            stop_reason = (
                "pessoa perto do caminho: robô simulado para antes dela")
            walked = path[:index] if index > 0 else [pos]
            break
        walked.append(pos)
    reached = stopped_at is None
    level = "green" if reached else "yellow"
    return _base(item, level,
                 warnings=[] if reached else [stop_reason],
                 path=[list(p) for p in path],
                 walked=[list(p) for p in walked],
                 stop_points=[list(s) for s in stops if s in path],
                 stopped_at=list(stopped_at) if stopped_at else None,
                 reached_goal=reached,
                 grid=_render(w, h, start_c, goal_c, blocked, people_c,
                              walked, stops, stopped_at),
                 note="simulação apenas; nenhum robô real se moveu")


def _render(w, h, start, goal, blocked, people, walked, stops, stopped):
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            pos = (x, y)
            if pos == stopped:
                row.append("X")
            elif pos == start:
                row.append("S")
            elif pos == goal:
                row.append("G")
            elif pos in people:
                row.append("P")
            elif pos in blocked:
                row.append("#")
            elif pos in stops:
                row.append("o")
            elif pos in walked:
                row.append("*")
            else:
                row.append(".")
        rows.append("".join(row))
    return rows


def robot_black_box_log(events):
    """47. Plain-language robot log: what it did, stopped, and why."""
    item = 47
    lines, stops, unknown, chain = [], 0, 0, "inicio"
    for event in events or []:
        if not isinstance(event, dict):
            unknown += 1
            continue
        action = _anonymize(event.get("action", "ação sem nome"))
        if _forbidden(action):
            return _refused(item, "registro de ação proibida")
        status = str(event.get("status", "")).lower()
        reason = _anonymize(event.get("reason", "")).strip()
        when = _anonymize(event.get("time", "sem hora"))
        if status in ("stopped", "parou", "stop"):
            stops += 1
            if not reason:
                unknown += 1
                reason = "motivo não registrado (conferir com responsável)"
            lines.append(f"{when}: parou — {reason}")
        elif status in ("done", "feito", "ok"):
            lines.append(f"{when}: fez {action}" +
                         (f" — {reason}" if reason else ""))
        else:
            unknown += 1
            lines.append(f"{when}: {action} (estado não explicado)")
        chain = hashlib.sha256(f"{chain}|{lines[-1]}".encode()).hexdigest()
    level = "yellow" if unknown else "green"
    if not lines:
        level = "yellow"
    return _base(item, level,
                 warnings=(["há paradas/estados sem explicação"]
                           if unknown else []),
                 lines=lines, stops=stops, unexplained=unknown,
                 checksum=chain[:16],
                 note="registro legível; dados pessoais são removidos")


def adapter_conformance_badge(adapter_or_checks):
    """48. Public pass/fail seal for a manufacturer adapter (draft)."""
    item = 48
    required = ("has_telemetry", "has_execute", "has_safe_stop",
                "certified_layer_declared", "telemetry_has_state")
    if isinstance(adapter_or_checks, dict):
        checks = {name: adapter_or_checks.get(name) is True
                  for name in required}
    else:
        try:
            from automation_robot_control import adapter_conformance_check
            result = adapter_conformance_check(adapter_or_checks)
            checks = {name: bool(result["checks"].get(name))
                      for name in required}
        except Exception:
            checks = {name: False for name in required}
    failed = [name for name, ok in checks.items() if not ok]
    passed = not failed
    return _base(item, "green" if passed else "red",
                 [] if passed else [f"reprovado em: {', '.join(failed)}"],
                 checks=checks, failed=failed,
                 badge="APROVADO no teste de conformidade" if passed
                       else "REPROVADO no teste de conformidade",
                 note="selo é rascunho público do teste; não é "
                      "certificação de segurança nem libera robô real")


def shadow_mode_report(robot_plan, human_actions):
    """49. Shadow mode: what the robot would do vs what the human did."""
    item = 49
    def norm(actions):
        out = []
        for a in actions or []:
            if isinstance(a, dict):
                out.append((str(a.get("action", "")).strip().lower(),
                            str(a.get("target", "")).strip().lower()))
            else:
                out.append((str(a).strip().lower(), ""))
        return out
    robot, human = norm(robot_plan), norm(human_actions)
    if any(_forbidden(a) for a, _ in robot + human):
        return _refused(item, "plano em modo sombra")
    total = max(len(robot), len(human))
    if total == 0:
        return _base(item, "yellow", warnings=["sem ações para comparar"],
                     agreement_pct=0.0, divergences=[])
    divergences, matches = [], 0
    for i in range(total):
        r = robot[i] if i < len(robot) else None
        hu = human[i] if i < len(human) else None
        if r == hu:
            matches += 1
        else:
            divergences.append({"step": i + 1, "robot_would": r,
                                "human_did": hu})
    safety_div = any((d["robot_would"] or ("",))[0] in ("stop", "parar")
                     or (d["human_did"] or ("",))[0] in ("stop", "parar")
                     for d in divergences)
    level = "yellow" if divergences else "green"
    return _base(item, level,
                 warnings=(["divergência envolve parada: revisar antes "
                            "de qualquer piloto"] if safety_div else
                           ["há divergências para revisar"]
                           if divergences else []),
                 agreement_pct=round(100.0 * matches / total, 1),
                 divergences=divergences,
                 note="modo sombra: robô não executou nada")


def humanoid_market_helper_plan(box_kg, limit_kg=15.0,
                                nearest_person_m=None,
                                min_person_distance_m=1.5,
                                path_clear=True, supervisor=""):
    """50. Market humanoid carrying a box: weight limit, person = stop."""
    item = 50
    weight, limit = _num(box_kg), _num(limit_kg, 15.0)
    if weight is None or weight <= 0 or not limit or limit <= 0:
        return _base(item, "red", ["peso da caixa ou limite inválido"])
    if not str(supervisor or "").strip():
        return _base(item, "yellow",
                     warnings=["falta pessoa responsável acompanhando"],
                     boxes_needed=math.ceil(weight / limit))
    distance = _num(nearest_person_m)
    if distance is not None and distance < _num(min_person_distance_m, 1.5):
        return _base(item, "red",
                     ["pessoa perto demais: plano é parar e esperar"],
                     action="stop_and_wait", boxes_needed=math.ceil(weight / limit))
    if not path_clear:
        return _base(item, "yellow", warnings=["caminho não está livre"],
                     action="wait_for_clear_path")
    if weight > limit:
        return _base(item, "yellow",
                     warnings=[f"caixa de {weight:g} kg passa do limite "
                               f"de {limit:g} kg: dividir a carga"],
                     action="split_load",
                     boxes_needed=math.ceil(weight / limit))
    return _base(item, "green", action="carry_plan",
                 boxes_needed=1,
                 steps=["responsável confere a caixa",
                        "caminho livre conferido",
                        "parar se pessoa chegar perto",
                        "entregar e registrar"],
                 note="plano apenas; humanoide real não foi comandado")


def beach_cleanup_robot_record(collected, supervisor="",
                               wildlife_present=False, area=""):
    """51. Beach/park cleanup record by litter type (draft report)."""
    item = 51
    hazardous_words = ("seringa", "syringe", "químico", "chemical",
                       "bateria", "battery", "vidro quebrado", "agulha")
    counts, hazardous = {}, []
    for kind, amount in (collected or {}).items():
        n = int(_num(amount, 0) or 0)
        if n <= 0:
            continue
        counts[str(kind)] = n
        if any(word in str(kind).lower() for word in hazardous_words):
            hazardous.append(str(kind))
    total = sum(counts.values())
    warnings = []
    if hazardous:
        warnings.append("item perigoso: robô não pega; chamar humano "
                        "com equipamento: " + ", ".join(hazardous))
    if wildlife_present:
        warnings.append("animal silvestre no local: parar e afastar")
    if not str(supervisor or "").strip():
        warnings.append("falta pessoa responsável pelo registro")
    level = "red" if wildlife_present else ("yellow" if warnings else "green")
    return _base(item, level, warnings=warnings, area=str(area or ""),
                 collected=counts, total_items=total,
                 by_type=dict(sorted(counts.items(),
                                     key=lambda kv: -kv[1])),
                 report_draft=(f"Limpeza em {area or 'local'}: "
                               f"{total} itens recolhidos por tipo "
                               f"{counts}."),
                 note="rascunho de registro; nada foi enviado à prefeitura")


def roof_inspection_plan(photo_findings, owner_consent=False,
                         wind_kmh=None, electrical_risk=False):
    """52. Roof/gutter inspection from photos: alert, nobody climbs."""
    item = 52
    findings = [str(f).strip() for f in photo_findings or [] if str(f).strip()]
    if not owner_consent:
        return _base(item, "red",
                     ["sem consentimento do dono do imóvel não há inspeção"])
    wind = _num(wind_kmh)
    if wind is not None and wind > 40:
        return _base(item, "yellow",
                     warnings=["vento forte: adiar voo/inspeção"],
                     action="postpone")
    serious_words = ("rachadura", "crack", "vazamento", "leak", "cedendo",
                     "estrutura", "fio exposto", "telha quebrada")
    serious = [f for f in findings
               if any(w in f.lower() for w in serious_words)]
    warnings = []
    if electrical_risk:
        warnings.append("risco elétrico: só profissional habilitado, "
                        "ninguém sobe")
    if serious:
        warnings.append("achado sério na foto: chamar profissional; "
                        "não subir em escada para conferir")
    if not findings:
        warnings.append("nenhuma foto/achado informado ainda")
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, findings=findings,
                 serious_findings=serious,
                 steps=["fotografar de longe/robô autorizado",
                        "marcar achados na foto",
                        "humano decide chamar profissional"],
                 note="plano e alerta apenas; ninguém sobe no telhado")


def shared_fleet_booking(equipment, existing_bookings, start_min,
                         end_min, rules_accepted=False,
                         deposit_recorded=False, owner_consent=False):
    """53. Neighbourhood shared robot/equipment booking plan."""
    item = 53
    if _forbidden(equipment):
        return _refused(item, "equipamento")
    start, end = _num(start_min), _num(end_min)
    if start is None or end is None or end <= start:
        return _base(item, "red", ["horário de reserva inválido"])
    conflicts = []
    for booking in existing_bookings or []:
        if not isinstance(booking, dict):
            continue
        if str(booking.get("equipment", equipment)) != str(equipment):
            continue
        b_start, b_end = _num(booking.get("start_min")), _num(booking.get("end_min"))
        if b_start is not None and b_end is not None \
                and start < b_end and b_start < end:
            conflicts.append(booking)
    if conflicts:
        return _base(item, "red", ["horário já reservado para este equipamento"],
                     conflicts=len(conflicts))
    missing = []
    if not owner_consent:
        missing.append("consentimento do dono")
    if not rules_accepted:
        missing.append("regras aceitas")
    if not deposit_recorded:
        missing.append("caução registrada (valor combinado entre pessoas)")
    return _base(item, "yellow" if missing else "green",
                 warnings=[f"falta: {m}" for m in missing],
                 equipment=str(equipment), start_min=start, end_min=end,
                 note="agendamento em plano; nenhum pagamento foi feito")


# ------------------------------------------------------------ transport

def talking_bus_stop_plan(official_source, arrivals,
                          source_age_minutes=None):
    """54. Talking bus stop: voice + large text, official source only."""
    item = 54
    if not str(official_source or "").strip():
        return _base(item, "red",
                     ["sem fonte oficial não se anuncia horário "
                      "(não inventar)"])
    age = _num(source_age_minutes)
    if age is None or age > 30:
        return _base(item, "yellow",
                     warnings=["fonte oficial velha ou sem hora: "
                               "confirmar antes de anunciar"],
                     voice_text="", large_text=[])
    lines = []
    for arrival in arrivals or []:
        if not isinstance(arrival, dict):
            continue
        line = str(arrival.get("line", "?"))
        minutes = _num(arrival.get("minutes"))
        delay = _num(arrival.get("delay_minutes"), 0) or 0
        if minutes is None or minutes < 0:
            continue
        text = f"Linha {line}: {minutes:g} minutos"
        if delay > 0:
            text += f", atraso de {delay:g} minutos"
        lines.append(text)
    if not lines:
        return _base(item, "yellow",
                     warnings=["fonte oficial sem chegadas no momento"],
                     voice_text="Sem previsão oficial agora.",
                     large_text=["Sem previsão oficial agora."])
    return _base(item, "green", source=str(official_source),
                 voice_text=". ".join(lines) + ".",
                 large_text=lines,
                 note="texto pronto para voz/tela grande; nada foi falado")


def neighborhood_carpool_plan(driver_identity_checked=False,
                               passenger_identity_checked=False,
                               driver_consent=False,
                               passenger_consent=False,
                               seats=1, passengers=1, route=""):
    """55. Neighbourhood carpool: identity checked, route agreed."""
    item = 55
    if not (driver_identity_checked and passenger_identity_checked):
        return _base(item, "red",
                     ["identidade de motorista e passageiro precisa "
                      "ser conferida por humano antes"])
    if not (driver_consent and passenger_consent):
        return _base(item, "red", ["falta consentimento de alguém"])
    if _num(passengers, 0) > _num(seats, 0) or _num(seats, 0) <= 0:
        return _base(item, "red", ["passageiros acima dos lugares"])
    if not str(route or "").strip():
        return _base(item, "yellow", warnings=["trajeto não combinado"])
    return _base(item, "green", route=str(route),
                 steps=["conferir identidade pessoalmente",
                        "seguir trajeto combinado",
                        "avisar pessoa de confiança (humano envia)"],
                 note="plano apenas; ninguém é rastreado")


def parcel_pickup_plan(pickup_point, code_matches=False, attempts=0,
                       id_check_agreed=False, expired=False):
    """56. Parcel pickup at local shop with a code (plan/check only)."""
    item = 56
    if int(_num(attempts, 0) or 0) >= 3:
        return _base(item, "red",
                     ["muitas tentativas de código: lojista confere "
                      "pessoalmente"])
    if expired:
        return _base(item, "yellow",
                     warnings=["código vencido: loja emite outro "
                               "para a pessoa dona"])
    if not str(pickup_point or "").strip():
        return _base(item, "yellow", warnings=["ponto de retirada não definido"])
    if not code_matches:
        return _base(item, "yellow",
                     warnings=["código não confere: não entregar"])
    if not id_check_agreed:
        return _base(item, "yellow",
                     warnings=["combinar conferência de documento "
                               "na retirada"])
    return _base(item, "green", pickup_point=str(pickup_point),
                 steps=["mostrar código na loja",
                        "loja confere código e documento",
                        "registrar retirada"],
                 note="nenhum código foi gerado, guardado ou enviado aqui")


def vehicle_service_plan(current_km, last_service_km, interval_km,
                         months_since_service, interval_months,
                         quotes=()):
    """57. Car/motorbike service by km and time, quotes compared."""
    item = 57
    cur, last = _num(current_km), _num(last_service_km)
    ikm, months, imonths = _num(interval_km), _num(months_since_service), \
        _num(interval_months)
    if None in (cur, last, ikm, months, imonths) or ikm <= 0 or imonths <= 0 \
            or cur < last:
        return _base(item, "red", ["números de revisão inválidos"])
    km_used, km_left = cur - last, ikm - (cur - last)
    months_left = imonths - months
    due = km_left <= 0 or months_left <= 0
    soon = (not due) and (km_left <= 0.1 * ikm or months_left <= 1)
    clean_quotes = []
    for quote in quotes or []:
        if isinstance(quote, dict) and _num(quote.get("price")) is not None:
            clean_quotes.append({"shop": str(quote.get("shop", "oficina")),
                                 "price": _num(quote.get("price"))})
    clean_quotes.sort(key=lambda q: q["price"])
    level = "yellow" if (due or soon) else "green"
    warnings = []
    if due:
        warnings.append("revisão vencida por km ou tempo")
    elif soon:
        warnings.append("revisão perto de vencer")
    if due and not clean_quotes:
        warnings.append("pedir orçamentos antes de aprovar gasto")
    return _base(item, level, warnings=warnings, due=due, soon=soon,
                 km_since_service=km_used, km_left=km_left,
                 months_left=months_left, quotes=clean_quotes,
                 cheapest=clean_quotes[0] if clean_quotes else None,
                 note="comparação apenas; dono aprova antes de gastar")


def delivery_route_plan(stops, start=(0, 0)):
    """58. Shop delivery route: nearest-stop order, safe-stop checks."""
    item = 58
    pending, warnings = [], []
    for stop in stops or []:
        if not isinstance(stop, dict):
            continue
        x, y = _num(stop.get("x")), _num(stop.get("y"))
        if x is None or y is None:
            warnings.append("parada sem posição foi ignorada")
            continue
        entry = {"name": str(stop.get("name", "parada")), "x": x, "y": y,
                 "safe_stop": stop.get("safe_stop") is True,
                 "confirmation_required":
                     stop.get("confirmation_required", True) is not False}
        if not entry["safe_stop"]:
            warnings.append(f"parada sem local seguro confirmado: "
                            f"{entry['name']}")
        pending.append(entry)
    if not pending:
        return _base(item, "yellow", warnings=warnings or ["sem paradas"],
                     route=[], total_distance=0.0)
    cur = (_num(start[0], 0) or 0, _num(start[1], 0) or 0) \
        if isinstance(start, (list, tuple)) and len(start) == 2 else (0, 0)
    route, total = [], 0.0
    while pending:
        nxt = min(pending, key=lambda s: math.hypot(s["x"] - cur[0],
                                                    s["y"] - cur[1]))
        total += math.hypot(nxt["x"] - cur[0], nxt["y"] - cur[1])
        route.append(nxt)
        cur = (nxt["x"], nxt["y"])
        pending.remove(nxt)
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, route=route,
                 total_distance=round(total, 2),
                 checklist=["parar só em local seguro",
                            "confirmar recebimento com a pessoa",
                            "registrar entrega ou ausência"],
                 note="rota em plano; ninguém é rastreado")


def road_closure_alert(route_streets, closures):
    """59. Closed/flooded street on the usual route, official source."""
    item = 59
    route = {str(s).strip().lower() for s in route_streets or []}
    confirmed, unverified = [], []
    for closure in closures or []:
        if not isinstance(closure, dict):
            continue
        street = str(closure.get("street", "")).strip()
        if street.lower() not in route:
            continue
        entry = {"street": street,
                 "status": str(closure.get("status", "interditada"))}
        if str(closure.get("official_source", "")).strip():
            entry["official_source"] = str(closure["official_source"])
            confirmed.append(entry)
        else:
            unverified.append(entry)
    warnings = []
    if unverified:
        warnings.append("relato sem fonte oficial: não tratar como fato, "
                        "confirmar no órgão responsável")
    if confirmed:
        warnings.append("rua do caminho interditada segundo fonte oficial: "
                        "planejar outro caminho")
    level = "yellow" if (confirmed or unverified) else "green"
    return _base(item, level, warnings=warnings, confirmed=confirmed,
                 unverified=unverified,
                 note="alerta em plano; nenhuma mensagem foi enviada")


# --------------------------------------------------------- climate etc.

def family_emergency_plan(scenario, meeting_point="",
                          documents_ready=False, supplies=(),
                          members=1, official_guidance_source=""):
    """60. Family flood/blackout plan, printable checklist."""
    item = 60
    scenario = str(scenario or "").strip().lower()
    if scenario not in ("enchente", "flood", "apagão", "apagao", "blackout"):
        return _base(item, "yellow",
                     warnings=["cenário deve ser enchente ou apagão"])
    essential_groups = (("água", "agua"), ("lanterna",),
                        ("remédios", "remedios"), ("documentos",),
                        ("comida",), ("bateria", "pilhas"))
    have = {str(s).strip().lower() for s in supplies or []}
    missing = sorted(group[0] for group in essential_groups
                     if not any(name in have for name in group))
    warnings = []
    if not str(meeting_point or "").strip():
        warnings.append("falta ponto de encontro combinado")
    if not documents_ready:
        warnings.append("documentos importantes não separados/copiados")
    if missing:
        warnings.append("faltam itens: " + ", ".join(missing))
    if not str(official_guidance_source or "").strip():
        warnings.append("confirmar orientação no órgão oficial local")
    lines = [f"Plano da família — {scenario}",
             f"Ponto de encontro: {meeting_point or 'a combinar'}",
             "Levar: documentos, remédios, água, lanterna",
             "Não atravessar água de enchente; desligar energia se "
             "houver risco e chamar ajuda oficial"]
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, scenario=scenario,
                 members=int(_num(members, 1) or 1),
                 missing_supplies=missing, printable_lines=lines,
                 note="plano impresso/celular; em emergência real, "
                      "seguir órgão oficial")


def community_support_map(points):
    """61. Community support points, only confirmed ones are shown."""
    item = 61
    confirmed, pending = [], []
    for point in points or []:
        if not isinstance(point, dict):
            continue
        entry = {"name": str(point.get("name", "ponto")),
                 "type": str(point.get("type", "apoio"))}
        confirmations = int(_num(point.get("confirmed_by_count"), 0) or 0)
        age = _num(point.get("last_confirmed_days_ago"))
        if confirmations >= 2 and age is not None and age <= 30:
            confirmed.append(entry)
        else:
            pending.append(entry)
    warnings = (["pontos sem confirmação recente ficam fora do mapa"]
                if pending else [])
    if not confirmed:
        warnings.append("nenhum ponto confirmado ainda")
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, confirmed_points=confirmed,
                 pending_points=pending,
                 note="mapa em plano; confirmar no local antes de ir")


def extreme_heat_elder_plan(temp_c, official_source="",
                            neighbor_visit_agreed=False,
                            elder_consent=False, lives_alone=True):
    """62. Extreme-heat alert plan for an older person living alone."""
    item = 62
    temp = _num(temp_c)
    if temp is None:
        return _base(item, "red", ["temperatura inválida"])
    if not str(official_source or "").strip():
        return _base(item, "yellow",
                     warnings=["confirmar calor extremo em fonte oficial "
                               "antes de alertar"],
                     temp_c=temp)
    if temp < 35:
        return _base(item, "green", temp_c=temp,
                     note="sem calor extremo pelo número informado; "
                          "seguir fonte oficial")
    warnings = ["calor extremo: água, sombra, ambiente fresco"]
    if lives_alone and not neighbor_visit_agreed:
        warnings.append("combinar visita de vizinho/família")
    if lives_alone and not elder_consent:
        warnings.append("visita só com consentimento da pessoa")
    level = "red" if temp >= 40 and lives_alone \
        and not neighbor_visit_agreed else "yellow"
    return _base(item, level, warnings=warnings, temp_c=temp,
                 steps=["ligar/visitar nos horários combinados",
                        "conferir água e remédios guardados do calor",
                        "sinais de mal-estar: procurar atendimento "
                        "de saúde oficial"],
                 note="plano de alerta; nenhum diagnóstico é feito aqui")


def disaster_damage_record(items, official_channel=""):
    """63. Post-disaster damage record to request official help."""
    item = 63
    records, warnings = [], []
    for entry in items or []:
        if not isinstance(entry, dict):
            continue
        description = _anonymize(entry.get("description", "")).strip()
        if not description:
            continue
        record = {"description": description,
                  "photo_taken": entry.get("photo_taken") is True,
                  "room_or_area": str(entry.get("room_or_area", ""))}
        if not record["photo_taken"]:
            warnings.append(f"sem foto: {description}")
        records.append(record)
    if not records:
        warnings.append("nenhum dano registrado ainda")
    if not str(official_channel or "").strip():
        warnings.append("confirmar canal oficial de ajuda antes de pedir")
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, records=records,
                 total_items=len(records),
                 request_draft=("Pedido de ajuda oficial (rascunho): "
                                + "; ".join(r["description"]
                                            for r in records)),
                 note="rascunho apenas; nada foi enviado e dados "
                      "pessoais são removidos")


def emergency_kit_check(items):
    """64. Home emergency kit: expiry check and replacement list."""
    item = 64
    essential_groups = (("água", "agua"), ("lanterna",),
                        ("pilhas", "bateria"), ("primeiros socorros",),
                        ("documentos",))
    expired, expiring, have = [], [], set()
    for entry in items or []:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("name", "")).strip()
        if not name:
            continue
        have.add(name.lower())
        days = _num(entry.get("expiry_days_from_now"))
        if days is not None and days < 0:
            expired.append(name)
        elif days is not None and days <= 30:
            expiring.append(name)
        if int(_num(entry.get("quantity"), 1) or 0) <= 0:
            expired.append(name + " (sem estoque)")
    missing = sorted(group[0] for group in essential_groups
                     if not any(name in h or h in name
                                for name in group for h in have))
    warnings = []
    if expired:
        warnings.append("vencido/sem estoque: " + ", ".join(expired))
    if expiring:
        warnings.append("vence em até 30 dias: " + ", ".join(expiring))
    if missing:
        warnings.append("faltam itens básicos: " + ", ".join(missing))
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, expired=expired, expiring=expiring,
                 missing=missing,
                 replacement_list=expired + expiring + missing,
                 note="lista de reposição em plano; nenhuma compra feita")


def evacuation_drill_plan(participants, exits, target_seconds,
                          measured_seconds=None, safety_officer="",
                          accessibility_needs=False):
    """65. Evacuation drill: measured time and lessons (simulation)."""
    item = 65
    people, doors = int(_num(participants, 0) or 0), int(_num(exits, 0) or 0)
    target = _num(target_seconds)
    if people <= 0 or doors <= 0 or target is None or target <= 0:
        return _base(item, "red", ["participantes, saídas ou meta inválidos"])
    if not str(safety_officer or "").strip():
        return _base(item, "yellow",
                     warnings=["treino precisa de responsável de segurança"],
                     people_per_exit=round(people / doors, 1))
    measured = _num(measured_seconds)
    warnings, lessons = [], []
    if measured is None:
        lessons.append("medir o tempo no treino e registrar")
    elif measured > target:
        warnings.append(f"tempo {measured:g}s acima da meta {target:g}s")
        lessons.append("revisar gargalo: porta, escada ou aviso")
    else:
        lessons.append("meta atingida neste treino; repetir com calma")
    if accessibility_needs:
        lessons.append("incluir rota e ajuda para quem tem mobilidade "
                       "reduzida, combinado antes")
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, people_per_exit=round(people / doors, 1),
                 target_seconds=target, measured_seconds=measured,
                 lessons=lessons,
                 rules=["nunca trancar saída de verdade no treino",
                        "avisar que é treino",
                        "ponto de encontro e conferência por lista"],
                 note="treino simulado; seguir norma local e responsável")


# ---------------------------------------------------- internet safety

def suspicious_message_check(text):
    """72. Suspicious-message checker with explained warning signs."""
    item = 72
    low = str(text or "").lower()
    if not low.strip():
        return _base(item, "yellow", warnings=["mensagem vazia"],
                     signs=[], score=0)
    checks = [
        (("urgente", "agora mesmo", "última chance", "ultima chance",
          "em 1 hora", "hoje vence"),
         "pressa para você não pensar"),
        (("pix", "transfira", "pague agora", "boleto vencido"),
         "pedido de pagamento"),
        (("http://", "https://", "bit.ly", "tinyurl", "clique aqui",
          "acesse o link"),
         "link para clicar (não abrir)"),
        (("senha", "código de verificação", "codigo de verificacao",
          "token"),
         "pede senha ou código: banco/empresa séria não pede assim"),
        (("você ganhou", "voce ganhou", "prêmio", "premio", "sorteio"),
         "prêmio inesperado"),
        (("conta será bloqueada", "conta sera bloqueada", "cpf suspenso",
          "processo judicial"),
         "ameaça para assustar"),
        (("banco", "receita federal", "correios", "suporte oficial"),
         "finge ser órgão/empresa conhecida: conferir no canal oficial"),
    ]
    signs = [why for words, why in checks if any(w in low for w in words)]
    score = len(signs)
    level = "red" if score >= 3 else ("yellow" if score >= 1 else "green")
    advice = ("não clicar, não pagar, não passar código; procurar a "
              "empresa pelo canal oficial que você já conhece"
              if score else
              "sem sinais conhecidos, mas ainda confira remetente e "
              "pedido antes de agir")
    return _base(item, level, signs=signs, score=score, advice=advice,
                 note="análise do texto colado; nenhum link foi aberto")


def strong_password_vault_guide(family_members=1, vault_chosen=False):
    """73. Strong-password + family vault guide (stores no password)."""
    item = 73
    warnings = []
    if not vault_chosen:
        warnings.append("escolher um cofre de senhas conhecido da família")
    if int(_num(family_members, 1) or 1) < 1:
        return _base(item, "red", ["número de pessoas inválido"])
    return _base(
        item, "yellow" if warnings else "green", warnings=warnings,
        method=("para cada conta, senha única e longa: 4 ou mais palavras "
                "aleatórias + número + símbolo, gerada dentro do cofre"),
        steps=["instalar cofre de senhas em cada aparelho da família",
               "criar a senha-mestra longa e guardar recuperação em "
               "papel em local seguro",
               "trocar senhas repetidas, começando por e-mail e banco",
               "ligar verificação em duas etapas onde houver",
               "nunca mandar senha por mensagem nem anotar em foto"],
        note="guia apenas: nenhuma senha real é gerada, pedida ou guardada aqui")


def backup_check_plan(copies):
    """74. Family backup check: copies exist and really open."""
    item = 74
    clean = []
    for copy in copies or []:
        if not isinstance(copy, dict):
            continue
        clean.append({
            "location": str(copy.get("location", "cópia")),
            "offsite": copy.get("offsite") is True,
            "restore_tested": copy.get("restore_tested") is True,
            "last_verified_days_ago":
                _num(copy.get("last_verified_days_ago")),
        })
    warnings = []
    if len(clean) < 2:
        warnings.append("ter pelo menos 2 cópias em lugares diferentes")
    if clean and not any(c["offsite"] for c in clean):
        warnings.append("falta cópia fora de casa (nuvem ou casa de "
                        "pessoa de confiança)")
    if clean and not any(c["restore_tested"] for c in clean):
        warnings.append("testar abrir/restaurar de verdade, não só copiar")
    overdue = [c["location"] for c in clean
               if c["last_verified_days_ago"] is None
               or c["last_verified_days_ago"] > 30]
    if overdue:
        warnings.append("conferência mensal vencida: " + ", ".join(overdue))
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, copies=clean, copy_count=len(clean),
                 note="plano de conferência; nenhum arquivo foi copiado")


def child_mode_plan(approved_apps, guardian_approved=False,
                    age_band="", report_contents=()):
    """75. Child mode: guardian-approved list, simple report."""
    item = 75
    if not guardian_approved:
        return _base(item, "red",
                     ["lista precisa ser aprovada pelos responsáveis"])
    apps = [str(a).strip() for a in approved_apps or [] if str(a).strip()]
    spying = {"mensagens", "conversas", "localização contínua",
              "localizacao continua", "senhas"}
    bad_report = [str(r) for r in report_contents or []
                  if str(r).strip().lower() in spying]
    if bad_report:
        return _base(item, "red",
                     ["relatório não lê conversa nem rastreia a criança: "
                      + ", ".join(bad_report)])
    warnings = []
    if not apps:
        warnings.append("nenhum aplicativo aprovado ainda")
    if not str(age_band or "").strip():
        warnings.append("definir faixa de idade para limites adequados")
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, approved_apps=apps,
                 report=["tempo de uso por aplicativo",
                         "tentativas de abrir fora da lista"],
                 note="plano apenas; nenhuma configuração foi aplicada")


def email_breach_response(domain_only="", breach_source_official=False,
                          password_reused=False, has_2fa=False):
    """76. Email-leak response steps, in priority order."""
    item = 76
    domain = str(domain_only or "").strip().lower()
    if "@" in domain:  # never keep a full address
        domain = domain.split("@")[-1]
    warnings = []
    if not breach_source_official:
        warnings.append("confirmar vazamento em fonte oficial/conhecida; "
                        "desconfiar de aviso com link")
    steps = ["entrar no site oficial digitando o endereço você mesmo",
             "trocar a senha do e-mail primeiro"]
    if password_reused:
        steps.append("trocar a mesma senha em banco, redes e lojas")
        warnings.append("senha reutilizada: risco alto nas outras contas")
    if not has_2fa:
        steps.append("ligar verificação em duas etapas")
        warnings.append("sem verificação em duas etapas")
    steps += ["encerrar sessões desconhecidas",
              "conferir regras de encaminhamento do e-mail",
              "ficar atento a golpes usando seus dados"]
    level = "red" if password_reused and not has_2fa else "yellow"
    return _base(item, level, warnings=warnings, domain=domain,
                 steps=steps,
                 note="passo a passo apenas; nenhuma conta foi acessada")


def document_signature_summary(document_text):
    """77. Plain summary of what a document asks before signing."""
    item = 77
    text = str(document_text or "")
    low = text.lower()
    if not low.strip():
        return _base(item, "yellow", warnings=["documento vazio"],
                     summary=[], risk_flags=[])
    flags = []
    rules = [
        (("renovação automática", "renovacao automatica", "renova sozinho"),
         "renova sozinho: anotar data para cancelar se não quiser"),
        (("multa", "penalidade"), "tem multa/penalidade: conferir valor"),
        (("fidelidade", "permanência mínima", "permanencia minima"),
         "tempo mínimo preso ao contrato"),
        (("débito automático", "debito automatico", "cartão de crédito"),
         "cobrança automática: conferir valor e data"),
        (("compartilhar seus dados", "compartilhamento de dados"),
         "compartilha dados: conferir com quem"),
        (("arbitragem", "renuncia"), "cláusula jurídica forte: pedir "
                                     "explicação antes de assinar"),
    ]
    for words, why in rules:
        if any(w in low for w in words):
            flags.append(why)
    amounts = re.findall(r"R\$\s?[\d.]+,\d{2}", text)
    dates = re.findall(r"\b\d{2}/\d{2}/\d{4}\b", text)
    summary = []
    if amounts:
        summary.append("valores citados: " + ", ".join(amounts[:5]))
    if dates:
        summary.append("datas citadas: " + ", ".join(dates[:5]))
    summary += flags or ["nenhuma cláusula de risco conhecida encontrada; "
                         "ainda ler o documento inteiro"]
    return _base(item, "yellow" if flags else "green",
                 warnings=flags, summary=summary, risk_flags=flags,
                 amounts=amounts, dates=dates,
                 advice="não assinar se algo não ficou claro; pedir "
                        "explicação por escrito",
                 note="resumo simples; nada foi assinado")


def neighborhood_scam_diary(reports, share_consent=False):
    """78. Anonymised neighbourhood scam diary (draft alert)."""
    item = 78
    clean, categories = [], Counter()
    for report in reports or []:
        if isinstance(report, dict):
            text = _anonymize(report.get("text", "")).strip()
            category = str(report.get("category", "outro")).strip() or "outro"
        else:
            text, category = _anonymize(report).strip(), "outro"
        if text:
            clean.append({"category": category, "text": text})
            categories[category] += 1
    warnings = []
    if not clean:
        warnings.append("nenhum relato ainda")
    if clean and not share_consent:
        warnings.append("compartilhar só com consentimento de quem relatou")
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, reports=clean,
                 by_category=dict(categories),
                 alert_draft=("Golpes relatados no bairro (sem nomes): "
                              + "; ".join(f"{c}: {n}" for c, n in
                                          categories.items())),
                 note="relatos anonimizados; nada foi enviado aos vizinhos")


# ------------------------------------------------------------- languages

def emergency_phrases_local(language):
    """79. Emergency phrases in the local language, offline pack."""
    item = 79
    if essential_phrase_pack is None:
        return _base(item, "red", ["pacotes de frases indisponíveis"])
    pack = essential_phrase_pack(str(language or ""))
    if not pack.get("ok"):
        return _base(item, "yellow",
                     warnings=["língua sem pacote existente: não inventar "
                               "tradução; usar pictograma, mostrar texto "
                               "e procurar tradutor/intérprete local"],
                     language=str(language or ""), phrases={})
    phrases = {key: pack["phrases"][key]
               for key in ("need_help", "stop", "please_wait",
                           "responsible_called", "yes", "no")
               if key in pack["phrases"]}
    return _base(item, "green", language=pack["language"],
                 code=pack["code"], direction=pack["direction"],
                 phrases=phrases, offline=True,
                 review_status=pack["review_status"],
                 note="frases existentes do projeto; revisar com falante "
                      "nativo antes de uso crítico")


def menu_sign_photo_check(photo_text, forbidden_ingredients,
                          translated_text=""):
    """80. Menu/sign photo text: warn about forbidden ingredients."""
    item = 80
    original = str(photo_text or "").lower()
    translated = str(translated_text or "").lower()
    forbidden = [str(f).strip().lower() for f in forbidden_ingredients or []
                 if str(f).strip()]
    found = [f for f in forbidden if f in original or f in translated]
    warnings = []
    if found:
        warnings.append("ingrediente proibido aparece no texto: "
                        + ", ".join(found))
    if not translated:
        warnings.append("sem tradução conferida: confirmar com atendente "
                        "antes de comer")
    if not original:
        warnings.append("texto da foto vazio: tirar foto mais nítida")
    level = "red" if found else ("yellow" if warnings else "green")
    return _base(item, level, warnings=warnings, found_forbidden=found,
                 advice="alergia é séria: confirmar com a cozinha; "
                        "este plano não garante que é seguro",
                 note="confere texto já lido da foto; não traduz sozinho")


def real_life_language_lesson(situation, phrase_pairs=()):
    """81. Language lesson from real-life phrases the person supplied."""
    item = 81
    situation = str(situation or "").strip().lower()
    known = {"mercado", "trabalho", "médico", "medico", "transporte",
             "escola", "loja"}
    pairs, warnings = [], []
    for pair in phrase_pairs or []:
        if not isinstance(pair, dict):
            continue
        source = str(pair.get("source", "")).strip()
        translation = str(pair.get("translation", "")).strip()
        if source and translation:
            pairs.append({"source": source, "translation": translation,
                          "reviewed": pair.get("reviewed") is True})
    if situation not in known:
        warnings.append("situação fora da lista conhecida; aula genérica")
    if not pairs:
        warnings.append("sem frases fornecidas/revisadas: não inventar "
                        "tradução; trazer frases da vida real")
    if pairs and not all(p["reviewed"] for p in pairs):
        warnings.append("frases sem revisão de falante: marcar para revisar")
    steps = []
    for pair in pairs:
        steps.append(f"Ouvir e repetir: {pair['translation']} "
                      f"({pair['source']})")
    steps.append("usar uma frase de verdade hoje e anotar como foi")
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, situation=situation, phrases=pairs,
                 lesson_steps=steps,
                 note="aula em plano com frases fornecidas; nada inventado")


def native_review_queue(submissions):
    """82. Native-speaker review queue with public credit (draft)."""
    item = 82
    queue, approved, credits, warnings = [], [], [], []
    for sub in submissions or []:
        if not isinstance(sub, dict):
            continue
        entry = {"id": str(sub.get("id", "sem-id")),
                 "language": str(sub.get("language", "")),
                 "text": _anonymize(sub.get("text", ""))}
        if sub.get("reviewer_is_native") is True and \
                sub.get("reviewer_approved") is True:
            approved.append(entry)
            if sub.get("credit_consent") is True:
                credits.append({"id": entry["id"],
                                "credit": "revisão nativa (nome a "
                                          "confirmar com a pessoa)"})
        else:
            queue.append(entry)
            if sub.get("reviewer_approved") is True and \
                    sub.get("reviewer_is_native") is not True:
                warnings.append(f"{entry['id']}: aprovação só vale de "
                                "falante nativo")
    if queue:
        warnings.append(f"{len(queue)} tradução(ões) aguardando revisão nativa")
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, queue=queue, approved=approved,
                 public_credits_draft=credits,
                 note="fila e crédito em rascunho; nada foi publicado")


def shop_customer_reply_other_language(draft_reply, owner_reviewed=False,
                                       language="", price_or_promise_checked=False):
    """83. Shop reply in another language: draft reviewed by owner."""
    item = 83
    draft = str(draft_reply or "").strip()
    if not draft:
        return _base(item, "yellow", warnings=["rascunho vazio"])
    money_words = ("r$", "$", "€", "preço", "price", "desconto",
                   "discount", "entrega amanhã", "delivery tomorrow")
    warnings = []
    if not owner_reviewed:
        warnings.append("dono precisa revisar antes de qualquer envio")
    if any(w in draft.lower() for w in money_words) \
            and not price_or_promise_checked:
        warnings.append("rascunho fala de preço/prazo: conferir número "
                        "e promessa antes")
    if not str(language or "").strip():
        warnings.append("língua do cliente não informada")
    return _base(item, "yellow" if warnings else "green",
                 warnings=warnings, draft=draft, language=str(language or ""),
                 note="rascunho revisado pelo dono; nenhuma mensagem "
                      "foi enviada e tradução não foi inventada")


# Item number -> function, for discovery/tests.
ITEM_FUNCTIONS = {
    46: simulate_robot_2d_grid, 47: robot_black_box_log,
    48: adapter_conformance_badge, 49: shadow_mode_report,
    50: humanoid_market_helper_plan, 51: beach_cleanup_robot_record,
    52: roof_inspection_plan, 53: shared_fleet_booking,
    54: talking_bus_stop_plan, 55: neighborhood_carpool_plan,
    56: parcel_pickup_plan, 57: vehicle_service_plan,
    58: delivery_route_plan, 59: road_closure_alert,
    60: family_emergency_plan, 61: community_support_map,
    62: extreme_heat_elder_plan, 63: disaster_damage_record,
    64: emergency_kit_check, 65: evacuation_drill_plan,
    72: suspicious_message_check, 73: strong_password_vault_guide,
    74: backup_check_plan, 75: child_mode_plan,
    76: email_breach_response, 77: document_signature_summary,
    78: neighborhood_scam_diary, 79: emergency_phrases_local,
    80: menu_sign_photo_check, 81: real_life_language_lesson,
    82: native_review_queue,
    83: shop_customer_reply_other_language,
}
