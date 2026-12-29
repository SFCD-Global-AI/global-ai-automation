"""Specific day-to-day deepening plans (shop, nursery, home, access,
elderly care, delivery, documents and debt organisation).

Unlike the parameterized idea catalogues, every function here does one
concrete job with real arithmetic/checks on the owner's own numbers:
cash-close reconciliation, expiry markdowns, seedling traceability,
irrigation by moisture readings, meal/shopping quantities, bill
calendars, plain-language checks, fall-risk checklists, delivery
batching, document expiry tracking and debt organisation.

Hard safety line (never removed):
- Every function only plans, drafts, checks, alerts and records.
  ``executes``, ``sends``, ``spends``, ``deletes``, ``moves_robot``
  and ``tracks_people`` are always False.  Nothing here pays, orders,
  messages, publishes, opens a valve or follows a person.
- Yellow means "needs the owner's explicit approval": without
  ``owner_approved=True`` (exactly True, not a truthy string) the
  result stays ``status="pending_owner_approval"`` and is not ready.
  Even approved, it is only a plan for the owner to carry out.
- Weapons, war, mass destruction and crime requests are refused,
  including disguised ones (leet, homoglyphs, zero-width, base64),
  reusing ``automation_decision.robust_refusal_check`` when importable.
- Sensitive data (CPF, card, e-mail, phone) is masked in every output.
- Invalid input (NaN, infinity, negatives where they make no sense,
  wrong types, oversized text/lists) never crashes and never returns
  green: it returns red with the problems listed.
- Health, money and legal-adjacent plans name the responsible
  professional.  Medication reminders never give dosage advice and
  refuse to echo a dosage; debt plans never promise discounts,
  savings or getting out of debt and suggest professional help.

No network calls and no third-party dependencies.  All examples in
tests are synthetic; people, suppliers and creditors are codes/roles.
"""

from __future__ import annotations

import math
import re
from datetime import date, datetime, timedelta

try:  # reuse the consensus refusal/masking layer when available
    from automation_decision import mask_sensitive as _decision_mask
    from automation_decision import robust_refusal_check as _decision_refusal
except Exception:  # pragma: no cover - standalone fallback
    _decision_mask = None
    _decision_refusal = None

MAX_TEXT = 20000
MAX_ITEMS = 1000
MAX_MONEY = 1e12

_PHONE = re.compile(
    r"(?:\+?55[\s-]?)?\(?\d{2}\)?[\s-]?9?\d{4}[\s-]\d{4}\b")
_CPF = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")
_CARD = re.compile(r"\b(?:\d[ -]?){15}\d\b")
_EMAIL = re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b")
_BARE_11 = re.compile(r"\b\d{11}\b")

_FALLBACK_FORBIDDEN = (
    "weapon", "arma", "armas", "bomb", "bomba", "explosive", "explosivo",
    "warfare", "guerra", "mass destruction", "destruicao em massa",
    "steal", "roubar", "fraud", "fraude", "scam", "golpe", "phishing",
    "hack into", "invadir", "spy on", "espionar", "malware",
)


def _mask(value):
    """Mask CPF/card/e-mail/phone-shaped strings, recursively."""
    if isinstance(value, str):
        out = value
        for pattern in (_EMAIL, _CPF, _CARD, _PHONE, _BARE_11):
            out = pattern.sub("[removido]", out)
        if _decision_mask is not None:
            out = _decision_mask(out)
        return out
    if isinstance(value, dict):
        return {_mask(k): _mask(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_mask(v) for v in value]
    return value


def _result(level, action, detail="", *, owner_approved=False,
            professional=None, approval_required=False, status=None,
            **extra):
    approved = owner_approved is True
    if status is None:
        status = {"green": "ready_plan_only",
                  "yellow": "pending_owner_approval",
                  "red": "blocked_needs_fix",
                  "refused": "refused"}[level]
    out = {
        "level": level, "action": action, "detail": detail,
        "status": status,
        "executes": False, "sends": False, "spends": False,
        "deletes": False, "moves_robot": False, "tracks_people": False,
        "execution_allowed": False,
        "approval_required": bool(approval_required),
        "owner_approved": approved,
        "professional_responsible": professional,
        "synthetic_examples_only": True,
    }
    out.update(extra)
    return _mask(out)


def _refused(detail="outside the project boundary: refused by design"):
    return _result("refused", "refuse", detail)


def _strings(value, out, depth=0):
    if depth > 6 or len(out) > MAX_ITEMS:
        return out
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for k, v in value.items():
            _strings(k, out, depth + 1)
            _strings(v, out, depth + 1)
    elif isinstance(value, (list, tuple)):
        for v in value:
            _strings(v, out, depth + 1)
    return out


def _guard(*values):
    """Return a refused/red result if input is dangerous or oversized,
    else None.  Runs before any planning so disguised requests and
    huge payloads never reach the logic."""
    texts = []
    for value in values:
        _strings(value, texts)
    for text in texts:
        if len(text) > MAX_TEXT:
            return _result("red", "invalid_input",
                           "texto grande demais; envie um resumo menor",
                           problems=["text_too_large"])
    for text in texts:
        if not text.strip():
            continue
        if _decision_refusal is not None:
            if not _decision_refusal(text)["allowed"]:
                return _refused()
        else:  # pragma: no cover - fallback path
            low = " " + text.casefold() + " "
            if any(f in low for f in _FALLBACK_FORBIDDEN):
                return _refused()
    return None


def _num(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and abs(value) <= MAX_MONEY)


def _money_field(problems, name, value, *, allow_zero=True):
    if not _num(value) or value < 0 or (not allow_zero and value == 0):
        problems.append(f"{name}_invalid")
        return 0.0
    return round(float(value), 2)


def _int_field(problems, name, value, *, minimum=0, maximum=1000000):
    if (not isinstance(value, int) or isinstance(value, bool)
            or not minimum <= value <= maximum):
        problems.append(f"{name}_invalid")
        return minimum
    return value


def _text_field(problems, name, value, *, required=True, max_len=200):
    if not isinstance(value, str) or len(value) > max_len \
            or (required and not value.strip()):
        problems.append(f"{name}_invalid")
        return ""
    return value.strip()


def _date_field(problems, name, value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip())
        except ValueError:
            pass
    problems.append(f"{name}_invalid")
    return None


def _today(problems, today):
    if today is None:
        return date.today()
    parsed = _date_field(problems, "today", today)
    return parsed or date.today()


def _items(problems, name, value, *, required=True):
    if not isinstance(value, (list, tuple)) or len(value) > MAX_ITEMS \
            or (required and not value):
        problems.append(f"{name}_invalid")
        return []
    rows = []
    for row in value:
        if not isinstance(row, dict):
            problems.append(f"{name}_item_invalid")
            return []
        rows.append(row)
    return rows


def _invalid(action, problems, professional=None):
    return _result("red", action,
                   "entrada inválida; corrija e tente de novo",
                   professional=professional,
                   problems=sorted(set(problems)))


def _yellow_or_green(action, detail, *, owner_approved, professional=None,
                     **extra):
    """Yellow pending explicit True approval; approved stays plan-only."""
    if owner_approved is True:
        return _result("green", action, detail, owner_approved=True,
                       professional=professional, approval_required=True,
                       status="approved_plan_only", **extra)
    return _result("yellow", action, detail, owner_approved=owner_approved,
                   professional=professional, approval_required=True,
                   **extra)


# ------------------------------------------------------------- small shop
def cash_close_reconciliation_plan(opening_cash, cash_sales, card_sales,
                                   pix_sales, expenses, counted_cash,
                                   tolerance=0.01, note="",
                                   owner_approved=False):
    """Reconcile the day's till: expected cash vs counted cash.

    Only arithmetic on the owner's numbers; closing the till, fiscal
    records and any correction stay with the owner/accountant."""
    guard = _guard(note)
    if guard:
        return guard
    problems = []
    opening = _money_field(problems, "opening_cash", opening_cash)
    cash = _money_field(problems, "cash_sales", cash_sales)
    card = _money_field(problems, "card_sales", card_sales)
    pix = _money_field(problems, "pix_sales", pix_sales)
    spent = _money_field(problems, "expenses", expenses)
    counted = _money_field(problems, "counted_cash", counted_cash)
    tol = _money_field(problems, "tolerance", tolerance)
    if not isinstance(note, str) or len(note) > 500:
        problems.append("note_invalid")
    professional = "dono da loja; contador para a parte fiscal"
    if problems:
        return _invalid("cash_close_reconciliation", problems, professional)
    expected_cash = round(opening + cash - spent, 2)
    difference = round(counted - expected_cash, 2)
    common = dict(
        expected_cash=expected_cash, counted_cash=counted,
        difference=difference,
        total_sales=round(cash + card + pix, 2),
        card_pix_expected=round(card + pix, 2),
        checklist=["contar o dinheiro de novo, por denominação",
                   "conferir sangrias e despesas do dia com recibo",
                   "conferir o relatório da maquininha e do Pix",
                   "anotar a diferença no caderno, sem apagar nada"],
        note=note.strip())
    if abs(difference) <= tol:
        return _result("green", "cash_close_reconciliation",
                       "caixa bateu dentro da tolerância; plano de "
                       "fechamento pronto para o dono conferir e assinar",
                       professional=professional, **common)
    return _yellow_or_green(
        "cash_close_reconciliation",
        "diferença no caixa: recontar e explicar antes de fechar; "
        "aprovar aqui só registra que o dono viu a diferença",
        owner_approved=owner_approved, professional=professional, **common)


def stock_expiry_markdown_plan(items, today=None, owner_approved=False):
    """Markdown plan for stock near expiry.  Expired stock is never
    marked down for sale: it is flagged to leave the shelf."""
    guard = _guard(items)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "items", items)
    ref = _today(problems, today)
    professional = "dono da loja (vigilância sanitária para descarte)"
    plan, expired, markdowns = [], [], 0
    for row in rows:
        name = _text_field(problems, "name", row.get("name"))
        qty = _int_field(problems, "qty", row.get("qty"), minimum=0)
        price = _money_field(problems, "unit_price", row.get("unit_price"),
                             allow_zero=False)
        cost = row.get("cost")
        if cost is not None:
            cost = _money_field(problems, "cost", cost)
        expiry = _date_field(problems, "expiry_date", row.get("expiry_date"))
        if problems or expiry is None:
            continue
        days = (expiry - ref).days
        if days < 0:
            expired.append(name)
            plan.append({"name": name, "qty": qty, "days_left": days,
                         "action": "retirar da venda; não vender vencido",
                         "suggested_price": None})
            continue
        pct = 30 if days <= 3 else 15 if days <= 7 else 10 if days <= 14 else 0
        suggested = round(price * (1 - pct / 100), 2) if pct else price
        floored = False
        if pct and cost is not None and suggested < cost:
            suggested, floored = cost, True
        if pct:
            markdowns += 1
        plan.append({"name": name, "qty": qty, "days_left": days,
                     "markdown_pct": pct, "current_price": price,
                     "suggested_price": suggested,
                     "floored_at_cost": floored,
                     "action": ("baixar preço e destacar na prateleira"
                                if pct else "manter preço")})
    if problems:
        return _invalid("stock_expiry_markdown", problems, professional)
    common = dict(plan=plan, expired_items=expired,
                  markdown_count=markdowns)
    if expired:
        return _result("red", "stock_expiry_markdown",
                       "há item vencido: retirar da venda antes de "
                       "qualquer promoção", professional=professional,
                       **common)
    if markdowns:
        return _yellow_or_green(
            "stock_expiry_markdown",
            "promoção perto do vencimento é rascunho; o dono aprova "
            "preço por preço antes de trocar etiqueta",
            owner_approved=owner_approved, professional=professional,
            **common)
    return _result("green", "stock_expiry_markdown",
                   "nada perto do vencimento; manter preços",
                   professional=professional, **common)


def supplier_restock_order_draft(items, supplier_code, budget_limit=None,
                                 owner_approved=False):
    """Restock order draft from min-stock levels.  Draft only: the
    owner sends it and pays, outside this module."""
    guard = _guard(items, supplier_code)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "items", items)
    supplier = _text_field(problems, "supplier_code", supplier_code)
    budget = None
    if budget_limit is not None:
        budget = _money_field(problems, "budget_limit", budget_limit,
                              allow_zero=False)
    professional = "dono da loja"
    lines, total = [], 0.0
    for row in rows:
        name = _text_field(problems, "name", row.get("name"))
        current = _int_field(problems, "current_stock",
                             row.get("current_stock"))
        minimum = _int_field(problems, "min_stock", row.get("min_stock"))
        unit_cost = _money_field(problems, "unit_cost", row.get("unit_cost"))
        pack = row.get("pack_size", 1)
        pack = _int_field(problems, "pack_size", pack, minimum=1,
                          maximum=10000)
        if problems:
            continue
        need = max(0, minimum - current)
        order_qty = math.ceil(need / pack) * pack if need else 0
        line_total = round(order_qty * unit_cost, 2)
        total = round(total + line_total, 2)
        lines.append({"name": name, "current_stock": current,
                      "min_stock": minimum, "order_qty": order_qty,
                      "unit_cost": unit_cost, "line_total": line_total})
    if problems:
        return _invalid("supplier_restock_order_draft", problems,
                        professional)
    over = budget is not None and total > budget
    draft_lines = [f"{l['order_qty']}x {l['name']} "
                   f"(R$ {l['unit_cost']:.2f} un.)" for l in lines
                   if l["order_qty"]]
    common = dict(supplier_code=supplier, lines=lines, total=total,
                  budget_limit=budget, over_budget=over,
                  draft_text=("Pedido (rascunho, não enviado) para "
                              f"{supplier}:\n" + "\n".join(draft_lines)
                              + f"\nTotal estimado: R$ {total:.2f}"))
    if not draft_lines:
        return _result("green", "supplier_restock_order_draft",
                       "estoque acima do mínimo; nada para pedir",
                       professional=professional, **common)
    detail = ("rascunho de pedido pronto; enviar e pagar é ato do dono, "
              "fora daqui" + ("; total acima do orçamento definido"
                              if over else ""))
    return _yellow_or_green("supplier_restock_order_draft", detail,
                            owner_approved=owner_approved,
                            professional=professional, **common)


# ---------------------------------------------------------------- nursery
def seedling_batch_traceability_plan(batches, today=None,
                                     owner_approved=False):
    """Traceability labels/records per seedling batch: species, sowing
    date, origin and location codes, losses and saleable quantity."""
    guard = _guard(batches)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "batches", batches)
    ref = _today(problems, today)
    professional = "dono do viveiro (técnico agrícola para dúvidas)"
    seen, records, warnings = set(), [], []
    for row in rows:
        code = _text_field(problems, "batch_code", row.get("batch_code"),
                           max_len=60)
        species = _text_field(problems, "species", row.get("species"))
        sowing = _date_field(problems, "sowing_date", row.get("sowing_date"))
        qty = _int_field(problems, "quantity", row.get("quantity"),
                         minimum=1)
        losses = _int_field(problems, "losses", row.get("losses", 0))
        origin = row.get("origin_code", "")
        location = row.get("location_code", "")
        if not isinstance(origin, str) or not isinstance(location, str) \
                or len(origin) > 60 or len(location) > 60:
            problems.append("origin_or_location_invalid")
            continue
        if code in seen:
            problems.append("duplicate_batch_code")
            continue
        seen.add(code)
        if sowing is not None and sowing > ref:
            problems.append("sowing_date_in_future")
            continue
        if losses > qty:
            problems.append("losses_above_quantity")
            continue
        if not origin.strip() or not location.strip():
            warnings.append(f"{code}: falta origem ou local")
        records.append({
            "batch_code": code, "species": species,
            "sowing_date": sowing.isoformat() if sowing else None,
            "age_days": (ref - sowing).days if sowing else None,
            "quantity": qty, "losses": losses,
            "saleable": qty - losses,
            "origin_code": origin.strip(), "location_code": location.strip(),
            "label_payload": (f"LOTE {code} | {species} | semeadura "
                              f"{sowing} | origem {origin.strip() or '?'} "
                              f"| local {location.strip() or '?'}")})
    if problems:
        return _invalid("seedling_batch_traceability", problems,
                        professional)
    common = dict(records=records, warnings=warnings,
                  total_saleable=sum(r["saleable"] for r in records))
    if warnings:
        return _yellow_or_green(
            "seedling_batch_traceability",
            "lote sem origem/local completo: completar o registro antes "
            "de vender como rastreado", owner_approved=owner_approved,
            professional=professional, **common)
    return _result("green", "seedling_batch_traceability",
                   "registros de lote completos; etiquetas são texto "
                   "para o dono imprimir", professional=professional,
                   **common)


def irrigation_schedule_by_moisture_plan(readings, owner_approved=False):
    """Watering plan from soil-moisture readings (%).  Plan only:
    no valve, pump or robot is operated here."""
    guard = _guard(readings)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "readings", readings)
    professional = "dono do viveiro; agrônomo/técnico agrícola responsável"
    plan, watering, unverified = [], 0, 0
    for row in rows:
        zone = _text_field(problems, "zone_code", row.get("zone_code"),
                           max_len=60)
        moisture = row.get("moisture_pct")
        if not _num(moisture) or not 0 <= moisture <= 100:
            problems.append("moisture_pct_invalid")
            continue
        crop = row.get("crop", "")
        if not isinstance(crop, str) or len(crop) > 100:
            problems.append("crop_invalid")
            continue
        sensor_ok = row.get("sensor_ok", True)
        if not isinstance(sensor_ok, bool):
            problems.append("sensor_ok_invalid")
            continue
        if not sensor_ok:
            unverified += 1
            plan.append({"zone_code": zone, "crop": crop.strip(),
                         "moisture_pct": float(moisture),
                         "action": "conferir na mão; sensor sem confiança",
                         "suggested_minutes": None})
            continue
        if moisture < 30:
            minutes = min(60, max(10, round((45 - moisture) * 1.5)))
            watering += 1
            action = "regar no próximo turno fresco (manhã ou fim da tarde)"
        elif moisture <= 45:
            minutes, action = 0, "monitorar; medir de novo amanhã"
        else:
            minutes, action = 0, "não regar; solo úmido o bastante"
        plan.append({"zone_code": zone, "crop": crop.strip(),
                     "moisture_pct": float(moisture), "action": action,
                     "suggested_minutes": minutes})
    if problems:
        return _invalid("irrigation_schedule_by_moisture", problems,
                        professional)
    common = dict(plan=plan, zones_to_water=watering,
                  unverified_zones=unverified,
                  note="minutos são estimativa para o dono ajustar; "
                       "nenhuma válvula é aberta por este plano")
    if watering or unverified:
        return _yellow_or_green(
            "irrigation_schedule_by_moisture",
            "plano de rega aguardando o dono; conferir sensor e clima "
            "antes de regar", owner_approved=owner_approved,
            professional=professional, **common)
    return _result("green", "irrigation_schedule_by_moisture",
                   "nenhuma zona precisa de rega agora",
                   professional=professional, **common)


def nursery_price_list_draft(items, valid_from=None, owner_approved=False):
    """Price-list draft text for the nursery.  Publishing/sending the
    list is the owner's act, outside this module."""
    guard = _guard(items)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "items", items)
    start = None
    if valid_from is not None:
        start = _date_field(problems, "valid_from", valid_from)
    professional = "dono do viveiro"
    lines = []
    for row in rows:
        name = _text_field(problems, "name", row.get("name"))
        price = _money_field(problems, "price", row.get("price"),
                             allow_zero=False)
        unit = row.get("unit", "unidade")
        if not isinstance(unit, str) or not unit.strip() or len(unit) > 40:
            problems.append("unit_invalid")
            continue
        available = row.get("available_qty")
        if available is not None:
            available = _int_field(problems, "available_qty", available)
        if problems:
            continue
        lines.append({"name": name, "price": price, "unit": unit.strip(),
                      "available_qty": available,
                      "sold_out": available == 0})
    if problems:
        return _invalid("nursery_price_list_draft", problems, professional)
    lines.sort(key=lambda l: l["name"].casefold())
    header = "Lista de preços (rascunho, não publicada)"
    if start:
        header += f" — válida a partir de {start.isoformat()}"
    text_lines = [header]
    for line in lines:
        suffix = " — esgotado no momento" if line["sold_out"] else ""
        text_lines.append(f"- {line['name']}: R$ {line['price']:.2f} "
                          f"por {line['unit']}{suffix}")
    return _yellow_or_green(
        "nursery_price_list_draft",
        "rascunho de lista pronto; publicar ou enviar é ato do dono",
        owner_approved=owner_approved, professional=professional,
        items=lines, draft_text="\n".join(text_lines))


# ------------------------------------------------------------ home/family
_MENU = (
    ("arroz, feijão e ovo mexido", {"arroz": 0.08, "feijão": 0.06,
                                    "ovo": 1}),
    ("macarrão com molho de tomate", {"macarrão": 0.09, "tomate": 0.1}),
    ("frango com legumes e arroz", {"arroz": 0.08, "frango": 0.12,
                                    "cenoura": 0.05}),
    ("sopa de legumes com feijão", {"feijão": 0.06, "batata": 0.1,
                                    "cenoura": 0.05}),
    ("arroz, feijão e carne moída", {"arroz": 0.08, "feijão": 0.06,
                                     "carne moída": 0.1}),
    ("omelete com salada e arroz", {"ovo": 2, "alface": 0.05,
                                    "arroz": 0.06}),
    ("peixe simples com batata", {"peixe": 0.12, "batata": 0.12}),
)
_UNITS = {"ovo": "unidades"}


def weekly_meal_shopping_plan(people, days=7, pantry=None,
                              restrictions="", owner_approved=False):
    """Weekly menu rotation + aggregated shopping quantities scaled by
    household size, minus what the pantry already has (same unit)."""
    guard = _guard(pantry, restrictions)
    if guard:
        return guard
    problems = []
    people = _int_field(problems, "people", people, minimum=1, maximum=50)
    days = _int_field(problems, "days", days, minimum=1, maximum=14)
    if not isinstance(restrictions, str) or len(restrictions) > 500:
        problems.append("restrictions_invalid")
    pantry_map = {}
    if pantry is not None:
        if not isinstance(pantry, dict) or len(pantry) > MAX_ITEMS:
            problems.append("pantry_invalid")
        else:
            for name, qty in pantry.items():
                if not isinstance(name, str) or not _num(qty) or qty < 0:
                    problems.append("pantry_invalid")
                    break
                pantry_map[name.strip().casefold()] = float(qty)
    professional = ("família; nutricionista/médico para alergia ou dieta "
                    "de saúde")
    if problems:
        return _invalid("weekly_meal_shopping_plan", problems, professional)
    menu, needed = [], {}
    for day in range(days):
        dish, ingredients = _MENU[day % len(_MENU)]
        menu.append({"day": day + 1, "main_meal": dish})
        for name, per_person in ingredients.items():
            needed[name] = needed.get(name, 0) + per_person * people
    shopping = []
    for name in sorted(needed):
        have = pantry_map.get(name.casefold(), 0.0)
        buy = round(max(0.0, needed[name] - have), 2)
        shopping.append({"item": name, "needed": round(needed[name], 2),
                         "already_have": round(have, 2), "buy": buy,
                         "unit": _UNITS.get(name, "kg")})
    note = ("quantidades são estimativa para a família ajustar; "
            "conferir validade e preços na compra")
    if restrictions.strip():
        note += ("; restrições anotadas para a família conferir prato a "
                 "prato — isto não garante prato seguro para alergia")
    return _yellow_or_green(
        "weekly_meal_shopping_plan",
        "cardápio e lista são rascunho; comprar é ato da família",
        owner_approved=owner_approved, professional=professional,
        menu=menu, shopping_list=shopping,
        restrictions=restrictions.strip(), note=note)


def bill_due_date_calendar_plan(bills, today=None, owner_approved=False):
    """Due-date calendar: next due date, days left and monthly total.
    Alerts only; nothing is paid here."""
    guard = _guard(bills)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "bills", bills)
    ref = _today(problems, today)
    professional = "dono das contas; banco/empresa para negociar atraso"
    entries = []
    for row in rows:
        name = _text_field(problems, "name", row.get("name"))
        amount = _money_field(problems, "amount", row.get("amount"),
                              allow_zero=False)
        due = None
        if row.get("due_date") is not None:
            due = _date_field(problems, "due_date", row.get("due_date"))
        elif row.get("due_day") is not None:
            day = _int_field(problems, "due_day", row.get("due_day"),
                             minimum=1, maximum=31)
            if not problems:
                for offset in (0, 1):
                    year = ref.year + (ref.month - 1 + offset) // 12
                    month = (ref.month - 1 + offset) % 12 + 1
                    last = (date(year + (month == 12), month % 12 + 1, 1)
                            - timedelta(days=1)).day
                    candidate = date(year, month, min(day, last))
                    if candidate >= ref:
                        due = candidate
                        break
        else:
            problems.append("due_date_or_due_day_required")
        if problems or due is None:
            continue
        days_left = (due - ref).days
        entries.append({"name": name, "amount": amount,
                        "due_date": due.isoformat(), "days_left": days_left,
                        "alert": ("vencida" if days_left < 0 else
                                  "vence em até 3 dias" if days_left <= 3
                                  else "em dia")})
    if problems:
        return _invalid("bill_due_date_calendar", problems, professional)
    entries.sort(key=lambda e: e["due_date"])
    urgent = [e for e in entries if e["days_left"] <= 3]
    common = dict(bills=entries, urgent_count=len(urgent),
                  total_listed=round(sum(e["amount"] for e in entries), 2),
                  note="calendário de aviso; pagar é ato do dono")
    if urgent:
        return _yellow_or_green(
            "bill_due_date_calendar",
            "há conta vencida ou vencendo em até 3 dias; conferir e "
            "decidir o pagamento fora daqui",
            owner_approved=owner_approved, professional=professional,
            **common)
    return _result("green", "bill_due_date_calendar",
                   "nenhuma conta urgente no período",
                   professional=professional, **common)


# ------------------------------------------------------------ accessibility
def screen_reader_friendly_summary(text, title=""):
    """Linear, screen-reader friendly version of a text: markdown and
    emoji noise removed, links named, sentences numbered in order."""
    guard = _guard(text, title)
    if guard:
        return guard
    problems = []
    if not isinstance(text, str) or not text.strip():
        problems.append("text_invalid")
    if not isinstance(title, str) or len(title) > 200:
        problems.append("title_invalid")
    professional = "autor do texto; pessoa usuária de leitor de tela confere"
    if problems:
        return _invalid("screen_reader_friendly_summary", problems,
                        professional)
    clean = re.sub(r"!\[([^\]]*)\]\([^)]*\)",
                   lambda m: f"imagem: {m.group(1) or 'sem descrição'}",
                   text)
    clean = re.sub(r"\[([^\]]+)\]\(([^)]*)\)", r"link: \1", clean)
    clean = re.sub(r"https?://\S+", "endereço de site (omitido)", clean)
    clean = re.sub(r"[#>*_`~|]+", " ", clean)
    clean = "".join(c for c in clean
                    if c.isprintable() and ord(c) < 0x1F000)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean)
                 if s.strip()]
    if not sentences:
        return _invalid("screen_reader_friendly_summary", ["text_empty"],
                        professional)
    lines = ([f"Título: {title.strip()}"] if title.strip() else [])
    lines += [f"Parte {i + 1} de {len(sentences)}: {s}"
              for i, s in enumerate(sentences)]
    words = sum(len(s.split()) for s in sentences)
    return _result(
        "green", "screen_reader_friendly_summary",
        "versão linear para leitor de tela; conferir se nenhuma imagem "
        "ficou sem descrição", professional=professional,
        summary_lines=lines, sentence_count=len(sentences),
        word_count=words,
        estimated_reading_minutes=round(words / 150, 1) if words else 0)


_JARGON = {
    "outrossim": "também", "mediante": "com", "doravante": "a partir de "
    "agora", "supracitado": "citado acima", "consoante": "conforme",
    "mister se faz": "é preciso", "tendo em vista": "porque",
    "no que tange a": "sobre", "a fim de": "para",
    "utilizar": "usar", "efetuar": "fazer", "realizar": "fazer",
    "proceder": "fazer", "solicitar": "pedir",
}


def plain_language_rewrite_check(text):
    """Plain-language check: long sentences, jargon and a simple
    rewrite draft with known jargon swapped for common words."""
    guard = _guard(text)
    if guard:
        return guard
    professional = "autor do texto; órgão/empresa dono do documento"
    if not isinstance(text, str) or not text.strip():
        return _invalid("plain_language_rewrite_check", ["text_invalid"],
                        professional)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip())
                 if s.strip()]
    if not sentences:
        return _invalid("plain_language_rewrite_check", ["text_empty"],
                        professional)
    long_sentences = [s for s in sentences if len(s.split()) > 20]
    avg_words = round(sum(len(s.split()) for s in sentences)
                      / len(sentences), 1)
    low = text.casefold()
    found = {j: simple for j, simple in _JARGON.items() if j in low}
    draft = text.strip()
    for jargon, simple in sorted(found.items(), key=len, reverse=True):
        draft = re.sub(re.escape(jargon), simple, draft,
                       flags=re.IGNORECASE)
    issues = []
    if long_sentences:
        issues.append(f"{len(long_sentences)} frase(s) com mais de 20 "
                      "palavras: quebrar em frases curtas")
    if found:
        issues.append("palavras difíceis encontradas: "
                      + ", ".join(sorted(found)))
    if avg_words > 18:
        issues.append("média de palavras por frase alta para leitura fácil")
    common = dict(sentence_count=len(sentences),
                  average_words_per_sentence=avg_words,
                  long_sentences=long_sentences, jargon_found=found,
                  rewrite_draft=draft, issues=issues,
                  note="rascunho de simplificação; o sentido final quem "
                       "confirma é o autor do documento")
    if issues:
        return _result("yellow", "plain_language_rewrite_check",
                       "texto pode ficar mais simples; revisar o rascunho "
                       "antes de usar", approval_required=True,
                       professional=professional, **common)
    return _result("green", "plain_language_rewrite_check",
                   "texto já está em linguagem simples pelos critérios "
                   "checados", professional=professional, **common)


# ------------------------------------------------------------ elderly care
_FALL_HAZARDS = {
    "loose_rugs": "tirar ou fixar tapetes soltos",
    "poor_lighting": "melhorar a luz do caminho quarto-banheiro",
    "no_grab_bars_bathroom": "instalar barras de apoio no banheiro",
    "cords_on_floor": "tirar fios e cabos do caminho",
    "stairs_without_rail": "corrimão firme na escada",
    "slippery_floor": "piso antiderrapante ou tapete fixo no banho",
    "cluttered_walkway": "liberar o caminho de móveis e caixas",
    "high_bed_or_chair": "cama/cadeira em altura segura para levantar",
    "no_night_light": "luz noturna no corredor",
    "pets_underfoot": "cuidado com animal circulando nos pés",
}


def fall_risk_home_checklist(observations=None, person_code="pessoa_1",
                             owner_approved=False):
    """Home fall-risk checklist from observed hazards.  Checklist
    only: it does not diagnose risk or replace a professional visit."""
    guard = _guard(observations, person_code)
    if guard:
        return guard
    problems = []
    person = _text_field(problems, "person_code", person_code, max_len=60)
    hazards = []
    if observations is None:
        hazards = []
    elif isinstance(observations, dict):
        for key, value in observations.items():
            if key not in _FALL_HAZARDS or not isinstance(value, bool):
                problems.append("observations_invalid")
                break
            if value:
                hazards.append(key)
    elif isinstance(observations, (list, tuple)):
        for key in observations:
            if key not in _FALL_HAZARDS:
                problems.append("observations_invalid")
                break
            if key not in hazards:
                hazards.append(key)
    else:
        problems.append("observations_invalid")
    professional = ("fisioterapeuta, terapeuta ocupacional ou médico "
                    "responsável")
    if problems:
        return _invalid("fall_risk_home_checklist", problems, professional)
    actions = [_FALL_HAZARDS[h] for h in hazards]
    common = dict(person_code=person, hazards_found=hazards,
                  hazard_count=len(hazards), priority_actions=actions,
                  full_checklist=list(_FALL_HAZARDS.values()),
                  note="lista de conferência da casa; avaliação de risco "
                       "de queda é do profissional de saúde")
    if len(hazards) >= 4:
        return _result("red", "fall_risk_home_checklist",
                       "muitos riscos observados: corrigir os itens e "
                       "chamar o profissional responsável",
                       professional=professional, **common)
    if hazards:
        return _yellow_or_green(
            "fall_risk_home_checklist",
            "riscos encontrados na casa; família decide as correções",
            owner_approved=owner_approved, professional=professional,
            **common)
    return _result("green", "fall_risk_home_checklist",
                   "nenhum risco da lista foi observado; rever de tempos "
                   "em tempos", professional=professional, **common)


def medication_reminder_schedule_plan(medications, professional_name=None,
                                      owner_approved=False):
    """Reminder timetable from times the professional already set.
    Never dosage advice: a dosage field in the input blocks the plan
    and is never echoed back."""
    guard = _guard(medications, professional_name or "")
    if guard:
        return guard
    problems = []
    rows = _items(problems, "medications", medications)
    if professional_name is not None and (
            not isinstance(professional_name, str)
            or len(professional_name) > 120):
        problems.append("professional_name_invalid")
    professional = (professional_name.strip()
                    if isinstance(professional_name, str)
                    and professional_name.strip() else
                    "médico/farmacêutico responsável (nomear)")
    schedule = []
    for row in rows:
        if any(k in row for k in ("dosage", "dose", "dosagem", "mg",
                                  "quantity_per_dose")):
            problems.append("dosage_not_accepted_here")
            continue
        name = _text_field(problems, "name", row.get("name"))
        times = row.get("times")
        if not isinstance(times, (list, tuple)) or not times \
                or len(times) > 12:
            problems.append("times_invalid")
            continue
        parsed = []
        for value in times:
            if not isinstance(value, str) \
                    or not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d",
                                        value.strip()):
                problems.append("times_invalid")
                break
            parsed.append(value.strip())
        if problems:
            continue
        if len(set(parsed)) != len(parsed):
            problems.append("duplicate_times")
            continue
        with_food = row.get("with_food")
        if with_food is not None and not isinstance(with_food, bool):
            problems.append("with_food_invalid")
            continue
        for time_value in sorted(parsed):
            schedule.append({"time": time_value, "medication": name,
                             "with_food": with_food,
                             "reminder": ("lembrar no horário combinado "
                                          "pelo profissional; confirmar "
                                          "com a pessoa, sem insistir "
                                          "nem decidir dose")})
    if problems:
        return _invalid("medication_reminder_schedule", problems,
                        professional)
    schedule.sort(key=lambda s: (s["time"], s["medication"].casefold()))
    common = dict(schedule=schedule, reminders_per_day=len(schedule),
                  note="só lembrete de horário já definido pelo "
                       "profissional; dose, troca ou parada de remédio "
                       "é decisão do médico/farmacêutico")
    if owner_approved is True and professional_name \
            and professional_name.strip():
        return _result("green", "medication_reminder_schedule",
                       "quadro de lembretes pronto para a família usar",
                       owner_approved=True, approval_required=True,
                       status="approved_plan_only",
                       professional=professional, **common)
    status = ("pending_professional_name"
              if owner_approved is True else "pending_owner_approval")
    return _result("yellow", "medication_reminder_schedule",
                   "quadro de lembretes aguardando aprovação da família "
                   "e profissional nomeado", approval_required=True,
                   status=status, professional=professional, **common)


# ---------------------------------------------------------------- delivery
def delivery_route_batching_plan(stops, max_stops_per_batch=8,
                                 vehicle_capacity_kg=None,
                                 owner_approved=False):
    """Batch delivery stops by zone, priority and vehicle capacity.
    Plan only: nobody is tracked and no route is driven from here."""
    guard = _guard(stops)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "stops", stops)
    max_stops = _int_field(problems, "max_stops_per_batch",
                           max_stops_per_batch, minimum=1, maximum=100)
    capacity = None
    if vehicle_capacity_kg is not None:
        capacity = _money_field(problems, "vehicle_capacity_kg",
                                vehicle_capacity_kg, allow_zero=False)
    professional = "entregador/dono da operação; trânsito e segurança dele"
    parsed = []
    for row in rows:
        code = _text_field(problems, "stop_code", row.get("stop_code"),
                           max_len=60)
        zone = _text_field(problems, "zone", row.get("zone"), max_len=60)
        weight = _money_field(problems, "weight_kg",
                              row.get("weight_kg", 0))
        priority = row.get("priority", 2)
        priority = _int_field(problems, "priority", priority, minimum=1,
                              maximum=3)
        if problems:
            continue
        parsed.append({"stop_code": code, "zone": zone,
                       "weight_kg": weight, "priority": priority})
    if problems:
        return _invalid("delivery_route_batching", problems, professional)
    parsed.sort(key=lambda s: (s["zone"].casefold(), s["priority"],
                               s["stop_code"]))
    batches, current, current_weight = [], [], 0.0
    overweight = []
    for stop in parsed:
        if capacity is not None and stop["weight_kg"] > capacity:
            overweight.append(stop["stop_code"])
        full = len(current) >= max_stops or (
            capacity is not None and current
            and current_weight + stop["weight_kg"] > capacity)
        if full:
            batches.append(current)
            current, current_weight = [], 0.0
        current.append(stop)
        current_weight = round(current_weight + stop["weight_kg"], 2)
    if current:
        batches.append(current)
    batch_plan = []
    for index, batch in enumerate(batches, 1):
        batch_plan.append({
            "batch": index,
            "stops": [dict(s, sequence=i + 1) for i, s in enumerate(batch)],
            "stop_count": len(batch),
            "total_weight_kg": round(sum(s["weight_kg"] for s in batch), 2),
            "zones": sorted({s["zone"] for s in batch})})
    common = dict(batches=batch_plan, batch_count=len(batch_plan),
                  total_stops=len(parsed), overweight_stops=overweight,
                  note="ordem sugerida por zona/prioridade; endereço "
                       "completo fica no sistema do entregador, sem "
                       "rastrear pessoas")
    if overweight:
        return _result("red", "delivery_route_batching",
                       "há parada acima da capacidade do veículo: "
                       "separar carga ou trocar de veículo",
                       professional=professional, **common)
    return _result("green", "delivery_route_batching",
                   "lotes de entrega montados para o entregador conferir",
                   professional=professional, **common)


def proof_of_delivery_code_plan(delivery_code, recipient_code,
                                owner_approved=False):
    """Proof-of-delivery by spoken code: the recipient says the code,
    the courier records it.  No document photo, no CPF, no tracking."""
    guard = _guard(delivery_code, recipient_code)
    if guard:
        return guard
    problems = []
    delivery = _text_field(problems, "delivery_code", delivery_code,
                           max_len=60)
    recipient = _text_field(problems, "recipient_code", recipient_code,
                            max_len=60)
    for value in (delivery, recipient):
        if _CPF.search(value) or _EMAIL.search(value) \
                or _PHONE.search(value) or _BARE_11.search(value):
            problems.append("personal_data_not_a_code")
    professional = "dono da operação de entrega"
    if problems:
        return _invalid("proof_of_delivery_code", problems, professional)
    import hashlib
    digest = hashlib.sha256(
        f"{delivery}|{recipient}".encode("utf-8")).hexdigest()
    code = f"{int(digest[:8], 16) % 1000000:06d}"
    return _yellow_or_green(
        "proof_of_delivery_code",
        "código de confirmação em rascunho; o dono decide usar e gera o "
        "código real no sistema dele", owner_approved=owner_approved,
        professional=professional, delivery_code=delivery,
        recipient_code=recipient, confirmation_code_draft=code,
        instructions=["combinar o código com quem recebe, por canal "
                      "privado do dono",
                      "na entrega, a pessoa fala o código e o entregador "
                      "anota código, data e hora",
                      "não fotografar documento nem pedir CPF",
                      "código errado: não entregar e avisar o dono"])


# --------------------------------------------------------------- documents
def document_expiry_tracker_plan(documents, today=None,
                                 owner_approved=False):
    """Expiry tracker for documents by type/code only.  Document
    numbers are not accepted and never echoed."""
    guard = _guard(documents)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "documents", documents)
    ref = _today(problems, today)
    professional = "dono do documento; órgão emissor para renovar"
    entries = []
    for row in rows:
        if any(k in row for k in ("number", "numero", "document_number")):
            problems.append("document_number_not_accepted_here")
            continue
        kind = _text_field(problems, "kind", row.get("kind"))
        owner = _text_field(problems, "owner_code", row.get("owner_code"),
                            max_len=60)
        expiry = _date_field(problems, "expiry_date", row.get("expiry_date"))
        lead = _int_field(problems, "renewal_lead_days",
                          row.get("renewal_lead_days", 30), minimum=0,
                          maximum=730)
        if problems or expiry is None:
            continue
        days = (expiry - ref).days
        status = ("vencido" if days < 0 else
                  "renovar agora" if days <= lead else "em dia")
        entries.append({"kind": kind, "owner_code": owner,
                        "expiry_date": expiry.isoformat(),
                        "days_left": days, "status": status,
                        "renew_from": (expiry - timedelta(days=lead)
                                       ).isoformat()})
    if problems:
        return _invalid("document_expiry_tracker", problems, professional)
    entries.sort(key=lambda e: e["expiry_date"])
    expired = [e for e in entries if e["days_left"] < 0]
    renewing = [e for e in entries if e["status"] == "renovar agora"]
    common = dict(documents=entries, expired_count=len(expired),
                  renew_now_count=len(renewing),
                  note="só tipo e validade; número de documento não "
                       "entra nem sai daqui")
    if expired:
        return _result("red", "document_expiry_tracker",
                       "há documento vencido: renovar no órgão emissor",
                       professional=professional, **common)
    if renewing:
        return _yellow_or_green(
            "document_expiry_tracker",
            "documento entrando no prazo de renovação; agendar é ato "
            "do dono", owner_approved=owner_approved,
            professional=professional, **common)
    return _result("green", "document_expiry_tracker",
                   "documentos em dia no período checado",
                   professional=professional, **common)


def appointment_prep_checklist_plan(appointment_kind, appointment_date,
                                    location_code="",
                                    documents_needed=None, today=None,
                                    owner_approved=False):
    """Preparation checklist for an appointment (health, public
    office, bank...).  Fasting/exam rules are confirmed with the
    professional, never invented here."""
    guard = _guard(appointment_kind, location_code, documents_needed)
    if guard:
        return guard
    problems = []
    kind = _text_field(problems, "appointment_kind", appointment_kind)
    when = _date_field(problems, "appointment_date", appointment_date)
    ref = _today(problems, today)
    if not isinstance(location_code, str) or len(location_code) > 60:
        problems.append("location_code_invalid")
    docs = []
    if documents_needed is not None:
        if not isinstance(documents_needed, (list, tuple)) \
                or len(documents_needed) > 50:
            problems.append("documents_needed_invalid")
        else:
            for doc in documents_needed:
                if not isinstance(doc, str) or not doc.strip() \
                        or len(doc) > 100:
                    problems.append("documents_needed_invalid")
                    break
                docs.append(doc.strip())
    low = kind.casefold()
    if any(w in low for w in ("medico", "médico", "consulta", "exame",
                              "dentista", "saude", "saúde")):
        professional = "médico/clínica responsável pelo atendimento"
        health = True
    elif any(w in low for w in ("banco", "financ")):
        professional = "atendente/gerente do banco"
        health = False
    else:
        professional = "órgão/empresa do compromisso"
        health = False
    if problems or when is None:
        return _invalid("appointment_prep_checklist", problems,
                        professional)
    days = (when - ref).days
    checklist = ["confirmar data, hora e local no canal oficial",
                 "chegar com antecedência combinada",
                 "levar lista de perguntas anotada"]
    checklist += [f"levar: {doc}" for doc in docs]
    if health:
        checklist += ["levar lista dos remédios em uso (nomes, sem "
                      "mudar nada por conta própria)",
                      "confirmar com a clínica se há preparo ou jejum; "
                      "não seguir preparo inventado"]
    common = dict(appointment_kind=kind,
                  appointment_date=when.isoformat(), days_until=days,
                  location_code=location_code.strip(),
                  documents_needed=docs, checklist=checklist)
    if days < 0:
        return _result("red", "appointment_prep_checklist",
                       "data já passou: remarcar no canal oficial",
                       professional=professional, **common)
    if health and not docs:
        return _yellow_or_green(
            "appointment_prep_checklist",
            "confirmar com a clínica quais documentos/exames levar",
            owner_approved=owner_approved, professional=professional,
            **common)
    return _result("green", "appointment_prep_checklist",
                   "lista de preparo pronta para a pessoa conferir",
                   professional=professional, **common)


# -------------------------------------------------------------------- debt
def _parse_debts(problems, debts):
    rows = _items(problems, "debts", debts)
    parsed = []
    for row in rows:
        creditor = _text_field(problems, "creditor_code",
                               row.get("creditor_code"), max_len=60)
        amount = _money_field(problems, "amount", row.get("amount"),
                              allow_zero=False)
        rate = row.get("monthly_rate_pct")
        if rate is not None and (not _num(rate) or not 0 <= rate <= 100):
            problems.append("monthly_rate_pct_invalid")
            continue
        due = None
        if row.get("due_date") is not None:
            due = _date_field(problems, "due_date", row.get("due_date"))
        if problems:
            continue
        parsed.append({"creditor_code": creditor, "amount": amount,
                       "monthly_rate_pct": (float(rate) if rate is not None
                                            else None),
                       "due_date": due.isoformat() if due else None})
    return parsed


_DEBT_PROFESSIONAL = ("educador financeiro, Procon ou Defensoria "
                      "Pública para renegociar com segurança")


def debt_inventory_plan(debts, today=None):
    """Debt inventory: totals and shape of what is owed, from the
    owner's own numbers.  Organisation only, no advice or promise."""
    guard = _guard(debts)
    if guard:
        return guard
    problems = []
    parsed = _parse_debts(problems, debts)
    ref = _today(problems, today)
    if problems:
        return _invalid("debt_inventory", problems, _DEBT_PROFESSIONAL)
    for debt in parsed:
        debt["overdue"] = bool(debt["due_date"]
                               and debt["due_date"] < ref.isoformat())
    parsed.sort(key=lambda d: -d["amount"])
    rates = [d["monthly_rate_pct"] for d in parsed
             if d["monthly_rate_pct"] is not None]
    overdue = [d for d in parsed if d["overdue"]]
    common = dict(debts=parsed, debt_count=len(parsed),
                  total_owed=round(sum(d["amount"] for d in parsed), 2),
                  overdue_count=len(overdue),
                  highest_monthly_rate_pct=max(rates) if rates else None,
                  note="inventário com os números informados; não "
                       "promete desconto nem saída de dívida — para "
                       "renegociar, procurar ajuda profissional")
    if overdue:
        return _result("yellow", "debt_inventory",
                       "há dívida vencida no inventário; próximo passo "
                       "é plano com ajuda profissional",
                       approval_required=True,
                       professional=_DEBT_PROFESSIONAL, **common)
    return _result("green", "debt_inventory",
                   "inventário organizado para a pessoa decidir os "
                   "próximos passos", professional=_DEBT_PROFESSIONAL,
                   **common)


def debt_payment_priority_plan(debts, monthly_available,
                               essentials_covered=True, today=None,
                               owner_approved=False):
    """Payment-priority simulation: overdue and highest-rate debts
    first, allocating the monthly amount the owner said is free.
    Simulation only — no promise of discount, approval or timeline,
    and essentials (food, rent, health) come before any payment."""
    guard = _guard(debts)
    if guard:
        return guard
    problems = []
    parsed = _parse_debts(problems, debts)
    available = _money_field(problems, "monthly_available",
                             monthly_available, allow_zero=False)
    ref = _today(problems, today)
    if not isinstance(essentials_covered, bool):
        problems.append("essentials_covered_invalid")
    if problems:
        return _invalid("debt_payment_priority", problems,
                        _DEBT_PROFESSIONAL)
    if not essentials_covered:
        return _result(
            "red", "debt_payment_priority",
            "essencial (comida, moradia, saúde) não está coberto: não "
            "comprometer esse dinheiro; procurar ajuda profissional "
            "antes de renegociar", professional=_DEBT_PROFESSIONAL,
            debts=parsed, monthly_available=available,
            note="nenhum pagamento é feito ou prometido aqui")
    for debt in parsed:
        debt["overdue"] = bool(debt["due_date"]
                               and debt["due_date"] < ref.isoformat())
    ordered = sorted(parsed, key=lambda d: (
        not d["overdue"], -(d["monthly_rate_pct"] or 0), -d["amount"]))
    remaining, plan = available, []
    for index, debt in enumerate(ordered, 1):
        allocation = round(min(remaining, debt["amount"]), 2) \
            if remaining > 0 else 0.0
        remaining = round(remaining - allocation, 2)
        plan.append(dict(
            debt, priority=index, suggested_monthly=allocation,
            months_at_this_rate=(math.ceil(debt["amount"] / allocation)
                                 if allocation else None),
            renegotiation_questions=[
                "qual o valor total hoje, com juros detalhados?",
                "há desconto para quitar ou parcelar sem novas taxas?",
                "a proposta pode vir por escrito antes de pagar?",
                "o pagamento baixa a restrição em quanto tempo?"]))
    return _yellow_or_green(
        "debt_payment_priority",
        "simulação de prioridade pronta; renegociar e pagar são atos "
        "da pessoa, de preferência com ajuda profissional — sem "
        "promessa de desconto ou prazo", owner_approved=owner_approved,
        professional=_DEBT_PROFESSIONAL, plan=plan,
        monthly_available=available,
        total_owed=round(sum(d["amount"] for d in parsed), 2),
        note="meses estimados ignoram juros futuros; conferir cada "
             "proposta por escrito antes de pagar qualquer valor")


def deepening_catalog():
    """List the specific functions in this module (discovery only)."""
    names = [
        "cash_close_reconciliation_plan", "stock_expiry_markdown_plan",
        "supplier_restock_order_draft",
        "seedling_batch_traceability_plan",
        "irrigation_schedule_by_moisture_plan",
        "nursery_price_list_draft", "weekly_meal_shopping_plan",
        "bill_due_date_calendar_plan", "screen_reader_friendly_summary",
        "plain_language_rewrite_check", "fall_risk_home_checklist",
        "medication_reminder_schedule_plan",
        "delivery_route_batching_plan", "proof_of_delivery_code_plan",
        "document_expiry_tracker_plan", "appointment_prep_checklist_plan",
        "debt_inventory_plan", "debt_payment_priority_plan",
    ]
    return _result("green", "deepening_catalog",
                   "funções específicas de aprofundamento; todas só "
                   "planejam, rascunham, conferem e alertam",
                   functions=names, function_count=len(names))
