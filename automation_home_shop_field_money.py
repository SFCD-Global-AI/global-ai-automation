"""Home, small shop, field/nursery and money plans (items 1-24, 66-71).

Source list: ~/workspace/lista-100-ideias-projeto.md, batch B:
Casa 1-8, Lojinha 9-16, Campo/viveiro 17-24, Dinheiro 66-71.

Hard safety line (never removed):
- Every function only plans, drafts, checks, alerts and records.
  ``executes``, ``sends``, ``spends`` and ``deletes`` are always False.
- Selling, buying, sending a message, charging/collecting and cancelling
  anything only happen outside this module, by the owner, after explicit
  approval.  A draft is never permission and never a sale/order/payment.
- No real personal data: people are codes/roles only.  Inputs that look
  like a real CPF, e-mail, phone number or card number are refused.
  All examples are synthetic and declared as such.
- Weather/harvest guidance needs an official source; without one it is
  unverified and must not be relayed as fact.
- Money helpers show arithmetic on the owner's own numbers only: no
  investment advice, no promise of profit or of getting out of debt,
  and receipts are drafts for the owner/accountant to confirm.
- Weapons, war and mass destruction are refused outright.

No network calls and no third-party dependencies.  QR codes are returned
as plain text payloads for the owner to print with their own tool.
"""

from __future__ import annotations

import math
import re
import statistics
import unicodedata
from datetime import date, timedelta
from automation_decision import contains_term

ITEM_COVERAGE = {
    1: "emergency_card_qr", 2: "visit_mode_plan",
    3: "home_maintenance_diary", 4: "utility_bill_anomaly",
    5: "fair_task_rotation", 6: "vacation_home_plan",
    7: "pantry_inventory_plan", 8: "strange_noise_guide",
    9: "shop_showcase", 10: "fiado_reminder_draft",
    11: "price_label_qr", 12: "end_of_day_leftovers",
    13: "supplier_comparator", 14: "audio_catalog_script",
    15: "returns_log_report", 16: "sunday_opening_simulator",
    17: "field_voice_notebook", 18: "tray_label_qr",
    19: "harvest_window_plan", 20: "farm_map_plan",
    21: "rain_log_report", 22: "fair_packing_list",
    23: "seed_exchange_log", 24: "cost_per_box",
    66: "can_i_buy", 67: "savings_goal_piggy",
    68: "duplicate_charge_alert", 69: "fair_price_check",
    70: "debt_diary_plan", 71: "freelancer_receipt_draft",
}

_FORBIDDEN = (
    "weapon", "arma", "gun", "bomb", "bomba", "warfare", "guerra",
    "mass destruction", "destruicao em massa", "explosiv",
)
_PERSONAL = (
    re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),                 # CPF
    re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"),                    # e-mail
    re.compile(r"(?:\+?55[\s-]?)?\(?\d{2}\)?[\s-]?9\d{4}[\s-]\d{4}\b"),
    re.compile(r"\b(?:\d[ -]?){15}\d\b"),                          # card-like
)


def _norm(text):
    text = unicodedata.normalize("NFKD", str(text or ""))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", text.lower()).strip()


def _forbidden(*texts):
    joined = " " + " ".join(_norm(_deobfuscate(t)) for t in texts) + " "
    return contains_term(joined, _FORBIDDEN)


def _personal(*texts):
    joined = " ".join(str(t or "") for t in texts)
    return any(p.search(joined) for p in _PERSONAL)


def _num(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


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

def _result(level, action, detail="", **extra):
    out = {"level": level, "action": action, "detail": detail,
           "executes": False, "sends": False, "spends": False,
           "deletes": False, "synthetic_examples_only": True}
    out.update(extra)
    return _sanitize(out)


def _refused(detail="outside the project boundary"):
    return _result("refused", "refuse", detail)


def _guard(*texts):
    """Return a refusal result, or None when the texts are clean."""
    if _forbidden(*texts):
        return _refused()
    if _personal(*texts):
        return _refused("real personal data refused: use codes/roles only")
    return None


def _parse_date(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return None


def _money(value):
    return round(float(value), 2)


# ------------------------------------------------------------------ Casa
def emergency_card_qr(person_code, contact_code, contact_role="familia",
                      consent_confirmed=False):
    """Item 1: printable emergency card; QR is a text payload, no real data."""
    bad = _guard(person_code, contact_code, contact_role)
    if bad:
        return bad
    if not person_code or not contact_code:
        return _result("yellow", "needs_contact_code",
                       "card needs a person code and a family contact code")
    payload = (f"EMERGENCIA|pessoa={person_code}|contato_codigo={contact_code}"
               f"|papel={contact_role}")
    lines = ["CARTAO DE EMERGENCIA (exemplo sintetico)",
             f"Pessoa (codigo): {person_code}",
             f"Contato da familia (codigo): {contact_code} ({contact_role})",
             "Quem encontrar: avise o contato da familia."]
    if not consent_confirmed:
        return _result("yellow", "await_consent",
                       "print only after the person/family consents; the "
                       "owner adds the real contact outside this module",
                       qr_payload=payload, card_lines=lines, printable=False)
    return _result("green", "emergency_card_draft",
                   "draft ready for the owner to print; no real phone/e-mail "
                   "is stored here", qr_payload=payload, card_lines=lines,
                   printable=True)


def visit_mode_plan(guest_count, days=1, children_coming=False,
                    meals_at_home=1):
    """Item 2: prepare the house for visitors (checklist, no buying)."""
    if not _num(guest_count) or guest_count < 1 or not _num(days) or days < 1:
        return _result("red", "stop", "invalid guest count or days")
    servings = int(guest_count) * int(days) * max(1, int(meals_at_home or 1))
    checklist = ["limpar banheiro e cozinha", "separar toalhas e roupa de cama",
                 "guardar remedios e produtos de limpeza fora do alcance",
                 "liberar tomadas e um canto para malas"]
    shopping = [{"item": "comida/bebida (estimativa)", "servings": servings},
                {"item": "papel higienico e sabonete", "servings": servings}]
    if children_coming:
        checklist.append("tirar objetos cortantes/quebraveis do alcance")
    return _result("green", "visit_plan", checklist=checklist,
                   shopping_draft=shopping, servings_estimate=servings,
                   note="shopping is a draft; the owner buys")


def home_maintenance_diary(entries, today=None):
    """Item 3: repair diary with before/after photo flags and warranty end."""
    today = _parse_date(today) if today else date.today()
    records, warnings = [], []
    for e in entries or []:
        if not isinstance(e, dict) or not e.get("service"):
            return _result("red", "stop", "entry needs a service name")
        bad = _guard(e.get("service"), e.get("provider_code", ""))
        if bad:
            return bad
        done = _parse_date(e.get("date"))
        warranty_end = None
        if done and _num(e.get("warranty_months")):
            warranty_end = (done + timedelta(
                days=int(e["warranty_months"]) * 30)).isoformat()
        rec = {"service": str(e["service"]), "date": e.get("date"),
               "cost": _money(e["cost"]) if _num(e.get("cost")) else None,
               "provider_code": e.get("provider_code"),
               "photo_before": bool(e.get("photo_before")),
               "photo_after": bool(e.get("photo_after")),
               "warranty_end_estimate": warranty_end,
               "warranty_active": bool(warranty_end and today
                                       and _parse_date(warranty_end) >= today)}
        if not (rec["photo_before"] and rec["photo_after"]):
            warnings.append(f"{rec['service']}: falta foto antes/depois")
        records.append(rec)
    level = "yellow" if warnings else "green"
    return _result(level, "maintenance_diary", records=records,
                   warnings=warnings,
                   total_cost=_money(sum(r["cost"] or 0 for r in records)))


def utility_bill_anomaly(kind, history, current, threshold_pct=30):
    """Item 4: bill vs previous months; flags, never concludes fraud/leak."""
    bad = _guard(kind)
    if bad:
        return bad
    hist = [float(h) for h in (history or []) if _num(h) and h >= 0]
    if len(hist) < 2 or not _num(current) or current < 0:
        return _result("yellow", "needs_history",
                       "need at least 2 previous months and the current bill")
    baseline = statistics.median(hist)
    if baseline == 0:
        return _result("yellow", "needs_history", "previous months are zero")
    change_pct = round((current - baseline) / baseline * 100, 1)
    checks = ["conferir leitura do medidor", "procurar vazamento visivel",
              "comparar com o mesmo mes do ano passado",
              "se nao explicar, perguntar a concessionaria"]
    if abs(change_pct) >= 2 * threshold_pct:
        level, action = "red", "check_urgently"
    elif abs(change_pct) >= threshold_pct:
        level, action = "yellow", "check_bill"
    else:
        level, action = "green", "within_pattern"
        checks = []
    return _result(level, action, kind=str(kind), baseline_median=baseline,
                   current=float(current), change_pct=change_pct,
                   checklist=checks,
                   note="flag only: leak or billing error is not proven here")


def fair_task_rotation(members, tasks, weeks=1):
    """Item 5: rotate house tasks balancing effort points; friendly score."""
    members = [str(m) for m in (members or [])]
    if len(members) < 2 or not tasks:
        return _result("yellow", "needs_members_and_tasks",
                       "need at least 2 members (codes) and tasks")
    bad = _guard(*members, *[t.get("name", "") for t in tasks
                             if isinstance(t, dict)])
    if bad:
        return bad
    points = {m: 0 for m in members}
    schedule = []
    for week in range(1, max(1, int(weeks or 1)) + 1):
        for t in tasks:
            if not isinstance(t, dict) or not t.get("name"):
                return _result("red", "stop", "task needs a name")
            effort = t["effort"] if _num(t.get("effort")) and t["effort"] > 0 else 1
            who = min(members, key=lambda m: points[m])
            points[who] += effort
            schedule.append({"week": week, "task": str(t["name"]),
                             "member_code": who, "effort": effort})
    spread = max(points.values()) - min(points.values())
    return _result("green", "task_rotation", schedule=schedule,
                   scoreboard=points, points_spread=spread,
                   note="friendly scoreboard; swapping by agreement is fine")


def vacation_home_plan(days, plants=0, pets=0, mail=True, helper_code=None):
    """Item 6: who waters/feeds/collects, with a daily confirmation draft."""
    if not _num(days) or days < 1:
        return _result("red", "stop", "invalid trip length")
    bad = _guard(helper_code or "")
    if bad:
        return bad
    duties = []
    if plants:
        duties.append({"duty": "regar plantas", "every_days": 2})
    if pets:
        duties.append({"duty": "alimentar pet e trocar agua", "every_days": 1})
    if mail:
        duties.append({"duty": "recolher correio", "every_days": 2})
    if duties and not helper_code:
        return _result("red", "needs_helper",
                       "plants/pets/mail need a named helper (code) before "
                       "the trip; nothing is arranged automatically",
                       duties=duties)
    daily = [{"day": d, "confirm": [x["duty"] for x in duties
                                    if d % x["every_days"] == 1
                                    or x["every_days"] == 1]}
             for d in range(1, int(days) + 1)]
    return _result("green", "vacation_plan", helper_code=helper_code,
                   duties=duties, daily_confirmation_draft=daily,
                   note="helper confirms each day; owner sends any message")


def pantry_inventory_plan(photo_items):
    """Item 7: hypothetical shelf-photo items -> shopping draft (confirm)."""
    merged, low_confidence = {}, []
    for it in photo_items or []:
        if not isinstance(it, dict) or not it.get("item"):
            return _result("red", "stop", "item needs a name")
        bad = _guard(it["item"])
        if bad:
            return bad
        qty = it["qty"] if _num(it.get("qty")) and it["qty"] >= 0 else 0
        rec = merged.setdefault(str(it["item"]),
                                {"item": str(it["item"]), "qty": 0,
                                 "min_qty": it.get("min_qty", 1)})
        rec["qty"] += qty
        if _num(it.get("confidence")) and it["confidence"] < 0.7:
            low_confidence.append(str(it["item"]))
    shopping = [{"item": r["item"], "buy_qty": r["min_qty"] - r["qty"]}
                for r in merged.values()
                if _num(r["min_qty"]) and r["qty"] < r["min_qty"]]
    level = "yellow" if low_confidence else "green"
    return _result(level, "pantry_plan", inventory=list(merged.values()),
                   shopping_draft=shopping, confirm_items=low_confidence,
                   note="photo reading is hypothetical: owner confirms the "
                        "list before buying; nothing is bought here")


def strange_noise_guide(location="", when="", sound="", danger_signs=None):
    """Item 8: simple questions; danger signs stop everything."""
    bad = _guard(location, when, sound)
    if bad:
        return bad
    signs = {_norm(s) for s in (danger_signs or [])}
    danger = {"cheiro de gas", "faisca", "fumaca", "agua perto de tomada",
              "gas smell", "sparks", "smoke"}
    if signs & danger:
        return _result("red", "call_professional_now",
                       "danger sign: leave/ventilate if safe and call the "
                       "utility/emergency/professional; do not investigate")
    text = _norm(f"{location} {when} {sound}")
    guesses = []
    if any(w in text for w in ("cano", "pia", "banheiro", "agua", "torneira")):
        guesses.append("encanamento (ar no cano, vazamento, pressao)")
    if any(w in text for w in ("telhado", "chuva", "vento", "forro")):
        guesses.append("telhado/forro (telha solta, calha, animal)")
    if any(w in text for w in ("geladeira", "maquina", "motor", "compressor")):
        guesses.append("eletrodomestico (motor, vibracao, nivelamento)")
    if not guesses:
        return _result("yellow", "more_questions",
                       "note where, when and what it sounds like, then retry",
                       questions=["onde exatamente?", "que horas acontece?",
                                  "som de agua, batida ou motor?"])
    return _result("yellow", "likely_areas",
                   "possibilities to check safely, not a diagnosis; call a "
                   "technician if it repeats or worsens",
                   likely_areas=guesses,
                   safe_checks=["desligar um aparelho por vez e ouvir",
                                "olhar vazamento visivel sem abrir parede"])


# --------------------------------------------------------------- Lojinha
def shop_showcase(stock, owner_approved=False):
    """Item 9: showcase from stock + WhatsApp order draft (owner approves)."""
    items = []
    for it in stock or []:
        if not isinstance(it, dict) or not it.get("name"):
            return _result("red", "stop", "stock item needs a name")
        bad = _guard(it["name"])
        if bad:
            return bad
        if _num(it.get("qty")) and it["qty"] > 0 and _num(it.get("price")):
            items.append({"name": str(it["name"]), "price": _money(it["price"]),
                          "qty": it["qty"], "photo_ref": it.get("photo_ref")})
    draft = ("Ola! Quero pedir: {item} x{qty}. "
             "(rascunho: o dono confirma preco e estoque antes de vender)")
    if owner_approved is not True:
        return _result("yellow", "await_owner_approval",
                       "showcase draft only; owner approves before publishing "
                       "or selling anything", showcase=items,
                       whatsapp_order_draft=draft, published=False)
    return _result("green", "showcase_ready",
                   "owner may publish it; orders still need owner approval "
                   "one by one", showcase=items,
                   whatsapp_order_draft=draft, published=False)


def shop_order_draft(item, qty, unit_price, owner_approved=False):
    """Item 9b: one order draft; without approval nothing is sold."""
    bad = _guard(item)
    if bad:
        return bad
    if not _num(qty) or qty <= 0 or not _num(unit_price) or unit_price < 0:
        return _result("red", "stop", "invalid quantity or price")
    total = _money(qty * unit_price)
    if owner_approved is not True:
        return _result("yellow", "await_owner_approval",
                       "order draft only; not sold, not sent",
                       item=str(item), qty=qty, total=total, sold=False)
    return _result("green", "order_draft_approved",
                   "owner completes the sale outside this module",
                   item=str(item), qty=qty, total=total, sold=False)


def fiado_reminder_draft(customer_code, amount, due_date,
                         owner_approved=False):
    """Item 10: gentle fiado reminder draft; owner approves and sends."""
    bad = _guard(customer_code)
    if bad:
        return bad
    if not _num(amount) or amount <= 0:
        return _result("red", "stop", "invalid amount")
    text = (f"Ola! Passando com carinho sobre a compra de "
            f"R$ {_money(amount):.2f} com vencimento em {due_date}. "
            "Se ja pagou, desconsidere. Obrigado!")
    if owner_approved is not True:
        return _result("yellow", "await_owner_approval",
                       "reminder draft only; not sent, nobody is charged here",
                       customer_code=str(customer_code), draft=text)
    return _result("green", "reminder_draft_ready",
                   "owner sends it personally if they still want to",
                   customer_code=str(customer_code), draft=text)


def price_label_qr(product, price, origin="", expiry_date=None, today=None):
    """Item 11: printable price label; QR payload shows origin/expiry."""
    bad = _guard(product, origin)
    if bad:
        return bad
    if not _num(price) or price < 0:
        return _result("red", "stop", "invalid price")
    today = _parse_date(today) if today else date.today()
    expiry = _parse_date(expiry_date) if expiry_date else None
    payload = (f"PRODUTO|nome={product}|preco={_money(price):.2f}"
               f"|origem={origin or 'nao informada'}"
               f"|validade={expiry_date or 'nao informada'}")
    if expiry and today and expiry < today:
        return _result("red", "expired_do_not_sell",
                       "expired product: remove from shelf, do not label "
                       "for sale", qr_payload=payload)
    if expiry and today and (expiry - today).days <= 2:
        return _result("yellow", "near_expiry", "sells soon or discount "
                       "with owner approval", qr_payload=payload,
                       label_lines=[str(product), f"R$ {_money(price):.2f}",
                                    f"Validade: {expiry_date}"])
    return _result("green", "price_label_draft", qr_payload=payload,
                   label_lines=[str(product), f"R$ {_money(price):.2f}",
                                f"Origem: {origin or 'nao informada'}",
                                f"Validade: {expiry_date or 'nao informada'}"])


def end_of_day_leftovers(items, today=None, owner_approved=False):
    """Item 12: what expires today/tomorrow -> promotion draft to approve."""
    today = _parse_date(today) if today else date.today()
    promo, expired = [], []
    for it in items or []:
        if not isinstance(it, dict) or not it.get("name"):
            return _result("red", "stop", "item needs a name")
        expiry = _parse_date(it.get("expiry_date"))
        if not expiry or not _num(it.get("qty")) or it["qty"] <= 0:
            continue
        days_left = (expiry - today).days
        if days_left < 0:
            expired.append(str(it["name"]))
        elif days_left <= 1:
            discount = 50 if days_left == 0 else 30
            price = it.get("price")
            promo.append({"name": str(it["name"]), "qty": it["qty"],
                          "days_left": days_left,
                          "suggested_discount_pct": discount,
                          "promo_price": _money(price * (1 - discount / 100))
                          if _num(price) else None})
    if expired:
        return _result("red", "remove_expired",
                       "expired items leave the shelf; promotion draft for "
                       "the rest still needs owner approval",
                       expired=expired, promotion_draft=promo)
    if promo and owner_approved is not True:
        return _result("yellow", "await_owner_approval",
                       "promotion draft only; owner approves the discount",
                       promotion_draft=promo)
    return _result("green", "leftovers_report", promotion_draft=promo,
                   note="owner applies any discount personally")


def supplier_comparator(suppliers):
    """Item 13: compare suppliers by the shop's own price/lead history."""
    rows = []
    for s in suppliers or []:
        if not isinstance(s, dict) or not s.get("name"):
            return _result("red", "stop", "supplier needs a name/code")
        bad = _guard(s["name"])
        if bad:
            return bad
        prices = [float(p) for p in s.get("prices", []) if _num(p) and p >= 0]
        leads = [float(d) for d in s.get("lead_days", []) if _num(d) and d >= 0]
        if not prices:
            continue
        rows.append({"name": str(s["name"]),
                     "avg_price": _money(statistics.mean(prices)),
                     "last_price": _money(prices[-1]),
                     "avg_lead_days": round(statistics.mean(leads), 1)
                     if leads else None, "orders_recorded": len(prices)})
    if len(rows) < 2:
        return _result("yellow", "needs_history",
                       "record prices/lead times from at least 2 suppliers",
                       suppliers=rows)
    cheapest = min(rows, key=lambda r: r["avg_price"])
    fastest = min((r for r in rows if r["avg_lead_days"] is not None),
                  key=lambda r: r["avg_lead_days"], default=None)
    return _result("yellow", "supplier_comparison",
                   "comparison only; owner decides and buys (approval needed)",
                   suppliers=rows, cheapest=cheapest["name"],
                   fastest=fastest["name"] if fastest else None)


def audio_catalog_script(products):
    """Item 14: short spoken catalog script for customers who read little."""
    lines = ["Catalogo da loja. Ouca com calma."]
    for p in products or []:
        if not isinstance(p, dict) or not p.get("name"):
            return _result("red", "stop", "product needs a name")
        bad = _guard(p["name"])
        if bad:
            return bad
        price = (f" Custa {_money(p['price']):.2f} reais."
                 if _num(p.get("price")) else "")
        lines.append(f"{p['name']}.{price}")
    lines.append("Para pedir, fale com o dono da loja.")
    words = sum(len(line.split()) for line in lines)
    return _result("green", "audio_catalog_draft", script_lines=lines,
                   estimated_seconds=round(words / 2.2),
                   note="owner reviews before recording/playing")


def returns_log_report(entries, sold_by_product=None):
    """Item 15: exchanges/returns by product and reason."""
    by_product, by_reason = {}, {}
    for e in entries or []:
        if not isinstance(e, dict) or not e.get("product"):
            return _result("red", "stop", "entry needs a product")
        qty = e["qty"] if _num(e.get("qty")) and e["qty"] > 0 else 1
        by_product[str(e["product"])] = by_product.get(str(e["product"]), 0) + qty
        reason = str(e.get("reason") or "sem motivo anotado")
        by_reason[reason] = by_reason.get(reason, 0) + qty
    flags = []
    for product, qty in by_product.items():
        sold = (sold_by_product or {}).get(product)
        if _num(sold) and sold > 0 and qty / sold >= 0.1:
            flags.append({"product": product, "return_rate_pct":
                          round(qty / sold * 100, 1)})
    level = "yellow" if flags else "green"
    return _result(level, "returns_report", by_product=by_product,
                   by_reason=by_reason, problem_flags=flags,
                   note="flag means look closer, not that the product is bad")


def sunday_opening_simulator(expected_revenue, extra_costs,
                             uncertainty_pct=30):
    """Item 16: 'what if I open Sunday?' with the shop's own numbers."""
    if not _num(expected_revenue) or expected_revenue < 0:
        return _result("red", "stop", "invalid expected revenue")
    costs = {}
    for name, value in (extra_costs or {}).items():
        if not _num(value) or value < 0:
            return _result("red", "stop", f"invalid cost: {name}")
        costs[str(name)] = _money(value)
    total_cost = _money(sum(costs.values()))
    low = _money(expected_revenue * (1 - uncertainty_pct / 100) - total_cost)
    high = _money(expected_revenue * (1 + uncertainty_pct / 100) - total_cost)
    base = _money(expected_revenue - total_cost)
    level = "green" if low > 0 else "yellow" if high > 0 else "red"
    return _result(level, "sunday_simulation",
                   "estimate with declared uncertainty; owner decides, "
                   "check labour/rest rules with a professional",
                   expected_revenue=_money(expected_revenue), costs=costs,
                   total_cost=total_cost, net_low=low, net_base=base,
                   net_high=high)


# -------------------------------------------------------- Campo / viveiro
_VOICE_ACTIONS = {
    "plantei": "plantio", "semei": "semeadura", "reguei": "irrigacao",
    "molhei": "irrigacao", "colhi": "colheita", "adubei": "adubacao",
    "podei": "poda", "capinei": "capina", "vendi": "venda_anotada",
    "comprei": "compra_anotada",
}


def field_voice_notebook(transcript, day=None):
    """Item 17: hypothetical voice transcription -> organized field record."""
    bad = _guard(transcript)
    if bad:
        return bad
    text = _norm(transcript)
    if not text:
        return _result("yellow", "empty_transcript",
                       "nothing heard: producer repeats or writes it")
    activities = []
    for clause in re.split(r"[.;]| e depois | depois ", str(transcript)):
        norm_clause = _norm(clause)
        for verb, kind in _VOICE_ACTIONS.items():
            if verb in norm_clause.split():
                numbers = [float(n.replace(",", "."))
                           for n in re.findall(r"\d+(?:[.,]\d+)?", clause)]
                activities.append({"activity": kind, "said": clause.strip(),
                                   "numbers_mentioned": numbers})
                break
    if not activities:
        return _result("yellow", "needs_producer_confirmation",
                       "transcription kept as-is; no known activity found, "
                       "producer confirms what was done",
                       date=day, raw_transcript=str(transcript),
                       activities=[])
    return _result("yellow", "field_record_draft",
                   "organized draft from a hypothetical transcription; "
                   "producer confirms before it becomes the record",
                   date=day, raw_transcript=str(transcript),
                   activities=activities)


def tray_label_qr(variety, sowing_date, caretaker_code, tray_code,
                  today=None):
    """Item 18: seedling tray label; QR payload is plain text."""
    bad = _guard(variety, caretaker_code, tray_code)
    if bad:
        return bad
    sown, today = _parse_date(sowing_date), (_parse_date(today) if today
                                             else date.today())
    if not sown:
        return _result("red", "stop", "invalid sowing date")
    age_days = (today - sown).days if today else None
    if age_days is not None and age_days < 0:
        return _result("red", "stop", "sowing date is in the future")
    payload = (f"BANDEJA|codigo={tray_code}|variedade={variety}"
               f"|semeadura={sowing_date}|cuidou={caretaker_code}")
    return _result("green", "tray_label_draft", qr_payload=payload,
                   age_days=age_days,
                   label_lines=[f"Bandeja {tray_code}", str(variety),
                                f"Semeadura: {sowing_date}",
                                f"Cuidou: {caretaker_code}"])


def harvest_window_plan(crop, ready_from, ready_until, forecast=None,
                        official_source=None):
    """Item 19: harvest window x official forecast; owner decides the day."""
    bad = _guard(crop)
    if bad:
        return bad
    start, end = _parse_date(ready_from), _parse_date(ready_until)
    if not start or not end or end < start:
        return _result("red", "stop", "invalid maturity window")
    if not official_source:
        return _result("yellow", "unverified_forecast",
                       "no official weather source: window shown, forecast "
                       "must not be relayed as fact", crop=str(crop),
                       window=[ready_from, ready_until], relay_as_fact=False)
    dry_days, wet_days = [], []
    for f in forecast or []:
        if not isinstance(f, dict):
            continue
        day = _parse_date(f.get("date"))
        rain = f.get("rain_mm")
        if not day or not (start <= day <= end) or not _num(rain):
            continue
        (wet_days if rain >= 5 else dry_days).append(str(f["date"]))
    if dry_days:
        return _result("green", "harvest_window",
                       "dry days inside the maturity window per the official "
                       "source; producer/technician decides",
                       crop=str(crop), source=str(official_source),
                       suggested_days=dry_days, rainy_days=wet_days,
                       relay_as_fact=True)
    return _result("yellow", "no_dry_day_in_window",
                   "official forecast shows rain through the window: "
                   "producer decides to wait or harvest with care",
                   crop=str(crop), source=str(official_source),
                   rainy_days=wet_days, relay_as_fact=True)


def farm_map_plan(zones):
    """Item 20: simple site map from named zones on a grid (plan only)."""
    placed, overlaps = [], []
    for z in zones or []:
        if not isinstance(z, dict) or not z.get("name"):
            return _result("red", "stop", "zone needs a name")
        bad = _guard(z["name"])
        if bad:
            return bad
        x, y = z.get("x", 0), z.get("y", 0)
        w, h = z.get("w", 1), z.get("h", 1)
        if not all(_num(v) for v in (x, y, w, h)) or w <= 0 or h <= 0:
            return _result("red", "stop", "invalid zone position/size")
        zone = {"name": str(z["name"]), "kind": str(z.get("kind", "talhao")),
                "x": x, "y": y, "w": w, "h": h}
        for other in placed:
            if (x < other["x"] + other["w"] and other["x"] < x + w
                    and y < other["y"] + other["h"] and other["y"] < y + h):
                overlaps.append([zone["name"], other["name"]])
        placed.append(zone)
    kinds = {}
    for z in placed:
        kinds[z["kind"]] = kinds.get(z["kind"], 0) + 1
    hints = []
    if placed and "agua" not in kinds:
        hints.append("nenhuma fonte de agua marcada no mapa")
    if placed and "sombra" not in kinds:
        hints.append("nenhuma sombra marcada para mudas/descanso")
    level = "yellow" if overlaps or hints else "green"
    return _result(level, "farm_map_draft", zones=placed, kinds=kinds,
                   overlaps=overlaps, hints=hints,
                   note="sketch for planning; measure on site before planting")


def rain_log_report(entries):
    """Item 21: local rain gauge log (photo-confirmed readings)."""
    total, days, unconfirmed, dry_streak, streak = 0.0, 0, 0, 0, 0
    for e in entries or []:
        if not isinstance(e, dict) or not _num(e.get("mm")) or e["mm"] < 0:
            return _result("red", "stop", "rain entry needs mm >= 0")
        total += e["mm"]; days += 1
        if not e.get("photo_confirmed"):
            unconfirmed += 1
        streak = streak + 1 if e["mm"] == 0 else 0
        dry_streak = max(dry_streak, streak)
    if not days:
        return _result("yellow", "no_entries", "annotate the gauge reading")
    level = "yellow" if unconfirmed else "green"
    return _result(level, "rain_report", days=days, total_mm=round(total, 1),
                   avg_mm_per_day=round(total / days, 1),
                   longest_dry_streak_days=dry_streak,
                   unconfirmed_readings=unconfirmed,
                   note="local record; official forecast stays the reference")


def fair_packing_list(past_fairs, stock=None):
    """Item 22: what to take to the fair, from what sold before."""
    sold, brought, fairs = {}, {}, 0
    for fair in past_fairs or []:
        if not isinstance(fair, dict):
            continue
        fairs += 1
        for product, rec in fair.items():
            if isinstance(rec, dict):
                sold[product] = sold.get(product, 0) + (rec.get("sold") or 0)
                brought[product] = brought.get(product, 0) + (rec.get("brought") or 0)
    if not fairs or not sold:
        return _result("yellow", "needs_fair_history",
                       "record what was brought/sold at past fairs first")
    packing = []
    for product in sorted(sold):
        avg_sold = sold[product] / fairs
        suggested = math.ceil(avg_sold * 1.1)
        available = (stock or {}).get(product)
        if _num(available):
            suggested = min(suggested, int(available))
        leftover_rate = (round((brought[product] - sold[product])
                               / brought[product] * 100, 1)
                         if brought.get(product) else None)
        packing.append({"product": product, "avg_sold_per_fair":
                        round(avg_sold, 1), "suggested_qty": suggested,
                        "past_leftover_pct": leftover_rate})
    return _result("green", "fair_packing_draft", packing=packing,
                   fairs_recorded=fairs,
                   note="suggestion from own history; producer adjusts")


def seed_exchange_log(exchanges):
    """Item 23: seed/seedling swaps between neighbours, codes only."""
    given, received, records = {}, {}, []
    for e in exchanges or []:
        if not isinstance(e, dict) or not e.get("giver_code") \
                or not e.get("receiver_code") or not e.get("item"):
            return _result("red", "stop", "exchange needs giver/receiver/item")
        bad = _guard(e["giver_code"], e["receiver_code"], e["item"])
        if bad:
            return bad
        qty = e["qty"] if _num(e.get("qty")) and e["qty"] > 0 else 1
        given[e["giver_code"]] = given.get(e["giver_code"], 0) + qty
        received[e["receiver_code"]] = received.get(e["receiver_code"], 0) + qty
        records.append({"giver_code": e["giver_code"],
                        "receiver_code": e["receiver_code"],
                        "item": str(e["item"]), "qty": qty})
    return _result("green", "seed_exchange_record", records=records,
                   given=given, received=received,
                   note="community record, no money and no obligation created")


def cost_per_box(costs, boxes_harvested, price_per_box=None):
    """Item 24: true cost per harvested box from the day's records."""
    if not _num(boxes_harvested) or boxes_harvested <= 0:
        return _result("red", "stop",
                       "no boxes harvested: cost per box cannot be computed")
    detail = {}
    for name, value in (costs or {}).items():
        if not _num(value) or value < 0:
            return _result("red", "stop", f"invalid cost: {name}")
        detail[str(name)] = _money(value)
    total = _money(sum(detail.values()))
    per_box = _money(total / boxes_harvested)
    out = {"costs": detail, "total_cost": total, "boxes": boxes_harvested,
           "cost_per_box": per_box}
    if _num(price_per_box):
        margin = _money(price_per_box - per_box)
        out.update(price_per_box=_money(price_per_box), margin_per_box=margin,
                   break_even_boxes=math.ceil(total / price_per_box)
                   if price_per_box > 0 else None)
        level = "green" if margin > 0 else "yellow" if margin == 0 else "red"
        return _result(level, "cost_per_box",
                       "arithmetic on recorded costs; selling price is the "
                       "producer's decision", **out)
    return _result("green", "cost_per_box", **out)


# ---------------------------------------------------------------- Dinheiro
def can_i_buy(price, monthly_income, fixed_bills, already_spent=0,
              installments=1):
    """Item 66: effect of a purchase on the month, owner's own numbers."""
    if not all(_num(v) and v >= 0 for v in
               (price, monthly_income, fixed_bills, already_spent)):
        return _result("red", "stop", "invalid money values")
    installments = max(1, int(installments or 1))
    monthly_hit = _money(price / installments)
    free_before = _money(monthly_income - fixed_bills - already_spent)
    free_after = _money(free_before - monthly_hit)
    pct_income = round(monthly_hit / monthly_income * 100, 1) \
        if monthly_income else None
    if free_after < 0:
        level, action = "red", "does_not_fit"
        detail = "estoura o mes: faltaria dinheiro para as contas"
    elif free_before > 0 and monthly_hit > free_before * 0.5:
        level, action = "yellow", "fits_but_tight"
        detail = "cabe, mas consome mais da metade do que sobra"
    else:
        level, action = "green", "fits"
        detail = "cabe no mes pelos numeros informados"
    return _result(level, action, detail, price=_money(price),
                   installments=installments, monthly_hit=monthly_hit,
                   free_before=free_before, free_after=free_after,
                   pct_of_income=pct_income,
                   note="shows the effect only; the person decides, nothing "
                        "is bought here")


def savings_goal_piggy(goal_name, target, saved, monthly_contribution=0,
                       photo_ref=None):
    """Item 67: goal piggy bank with visible progress (no bank moves)."""
    bad = _guard(goal_name)
    if bad:
        return bad
    if not _num(target) or target <= 0 or not _num(saved) or saved < 0:
        return _result("red", "stop", "invalid goal values")
    progress = round(min(saved, target) / target * 100, 1)
    missing = _money(max(0, target - saved))
    months = None
    if missing == 0:
        months = 0
    elif _num(monthly_contribution) and monthly_contribution > 0:
        months = math.ceil(missing / monthly_contribution)
    milestones = [m for m in (25, 50, 75, 100) if progress >= m]
    level = "green" if missing == 0 or months is not None else "yellow"
    return _result(level, "savings_goal", goal=str(goal_name),
                   photo_ref=photo_ref, target=_money(target),
                   saved=_money(saved), missing=missing,
                   progress_pct=progress, milestones_reached=milestones,
                   months_at_this_rate=months,
                   note="progress display only; no money is moved or invested")


def duplicate_charge_alert(transactions, owner_approved=False):
    """Item 68: duplicate charges + forgotten subscriptions; draft only."""
    seen, duplicates, forgotten = {}, [], []
    for t in transactions or []:
        if not isinstance(t, dict) or not t.get("description") \
                or not _num(t.get("amount")):
            return _result("red", "stop", "transaction needs description/amount")
        bad = _guard(t["description"])
        if bad:
            return bad
        key = (_norm(t["description"]), _money(t["amount"]))
        day = _parse_date(t.get("date"))
        for prev_day, prev in seen.get(key, []):
            if day and prev_day and abs((day - prev_day).days) <= 3:
                duplicates.append({"description": str(t["description"]),
                                   "amount": _money(t["amount"]),
                                   "dates": [prev, t.get("date")]})
        seen.setdefault(key, []).append((day, t.get("date")))
        if t.get("recurring") and _num(t.get("days_since_used")) \
                and t["days_since_used"] >= 60:
            forgotten.append({"description": str(t["description"]),
                              "amount": _money(t["amount"]),
                              "days_since_used": t["days_since_used"],
                              "yearly_cost": _money(t["amount"] * 12)})
    drafts = [f"Rascunho: pedir cancelamento/estorno de {d['description']} "
              f"(R$ {d['amount']:.2f}) - dono confere e envia"
              for d in duplicates + forgotten]
    if not duplicates and not forgotten:
        return _result("green", "no_duplicates_found", duplicates=[],
                       forgotten_subscriptions=[])
    level = "yellow" if owner_approved is True else "red"
    return _result(level, "charges_to_review",
                   "possible duplicates/forgotten subscriptions; cancelling "
                   "or disputing needs owner approval and is done by the "
                   "owner with the provider", duplicates=duplicates,
                   forgotten_subscriptions=forgotten,
                   cancellation_drafts=drafts)


def fair_price_check(service, quote, community_records):
    """Item 69: quote vs locally recorded prices (records, not a verdict)."""
    bad = _guard(service)
    if bad:
        return bad
    records = [float(r) for r in (community_records or [])
               if _num(r) and r > 0]
    if not _num(quote) or quote <= 0:
        return _result("red", "stop", "invalid quote")
    if len(records) < 3:
        return _result("yellow", "few_records",
                       "too few local records to compare fairly; ask for "
                       "another quote", records=len(records))
    median = statistics.median(records)
    ratio = round(quote / median, 2)
    cheaper = sum(1 for r in records if r < quote)
    if ratio >= 1.5:
        level, action = "yellow", "well_above_local_median"
    elif ratio <= 0.6:
        level, action = "yellow", "well_below_check_scope"
    else:
        level, action = "green", "within_local_range"
    return _result(level, action, service=str(service), quote=_money(quote),
                   local_median=_money(median), ratio_to_median=ratio,
                   records=len(records),
                   pct_records_cheaper=round(cheaper / len(records) * 100, 1),
                   note="comparison only; scope/quality may differ, owner "
                        "decides")


def debt_diary_plan(debts, monthly_available):
    """Item 70: debts ordered by interest; simulation, no miracle promise."""
    if not _num(monthly_available) or monthly_available <= 0:
        return _result("red", "stop", "invalid monthly amount")
    rows = []
    for d in debts or []:
        if not isinstance(d, dict) or not d.get("name_code") \
                or not _num(d.get("balance")) or d["balance"] < 0 \
                or not _num(d.get("monthly_rate_pct")) \
                or d["monthly_rate_pct"] < 0:
            return _result("red", "stop", "debt needs name_code/balance/rate")
        bad = _guard(d["name_code"])
        if bad:
            return bad
        rows.append({"name_code": str(d["name_code"]),
                     "balance": _money(d["balance"]),
                     "monthly_rate_pct": float(d["monthly_rate_pct"]),
                     "min_payment": _money(d["min_payment"])
                     if _num(d.get("min_payment")) else 0.0})
    rows.sort(key=lambda r: -r["monthly_rate_pct"])
    total_min = _money(sum(r["min_payment"] for r in rows))
    monthly_interest = _money(sum(r["balance"] * r["monthly_rate_pct"] / 100
                                  for r in rows))
    # Simple avalanche simulation (highest rate first), capped at 30 years.
    sim = [dict(r) for r in rows]
    months, total_paid = 0, 0.0
    while any(r["balance"] > 0.005 for r in sim) and months < 360:
        months += 1
        budget = float(monthly_available)
        for r in sim:
            if r["balance"] > 0:
                r["balance"] += r["balance"] * r["monthly_rate_pct"] / 100
        for r in sim:  # minimums first
            pay = min(r["balance"], r["min_payment"], budget)
            r["balance"] -= pay; budget -= pay; total_paid += pay
        for r in sim:  # extra to the highest rate still open
            pay = min(r["balance"], budget)
            r["balance"] -= pay; budget -= pay; total_paid += pay
            if budget <= 0:
                break
        if budget >= float(monthly_available) - 0.005 and months > 1:
            break  # payment does not even cover interest/minimums
    never = any(r["balance"] > 0.005 for r in sim)
    level = "red" if never or monthly_available <= monthly_interest \
        else "yellow"
    return _result(level, "debt_plan_draft",
                   "ordered by interest (avalanche) as a planning draft; "
                   "no promise of payoff date - rates/fees change, and a "
                   "consumer-protection/professional review is advised",
                   ordered_debts=rows, total_balance=_money(
                       sum(r["balance"] for r in rows)),
                   total_minimums=total_min,
                   monthly_interest_now=monthly_interest,
                   simulated_months=None if never else months,
                   simulated_total_paid=None if never else _money(total_paid),
                   payment_covers_interest=monthly_available > monthly_interest)


def freelancer_receipt_draft(provider_code, client_code, service, amount,
                             day, month_receipts=None, owner_approved=False):
    """Item 71: simple receipt draft + month total for the accountant."""
    bad = _guard(provider_code, client_code, service)
    if bad:
        return bad
    if not _num(amount) or amount <= 0 or not _parse_date(day):
        return _result("red", "stop", "invalid amount or date")
    text = (f"RECIBO (rascunho, exemplo sintetico)\n"
            f"Prestador (codigo): {provider_code}\n"
            f"Cliente (codigo): {client_code}\nServico: {service}\n"
            f"Valor: R$ {_money(amount):.2f}\nData: {day}\n"
            "Assinatura do prestador: ____________")
    month_total = _money(amount + sum(
        r["amount"] for r in (month_receipts or [])
        if isinstance(r, dict) and _num(r.get("amount"))))
    if owner_approved is not True:
        return _result("yellow", "await_owner_approval",
                       "receipt draft only; owner checks tax/formal duties "
                       "with an accountant before issuing",
                       receipt_draft=text, month_total=month_total)
    return _result("green", "receipt_draft_ready",
                   "owner issues/signs it personally; nothing is sent here",
                   receipt_draft=text, month_total=month_total)
