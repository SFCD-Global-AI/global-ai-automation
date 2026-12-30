"""Nursery / hortifruti business plans for GLOBAL AI AUTOMATION.

San, 2026-12-29: everything around a seedling nursery and fruit/vegetable
business -- sales, planting calendar, nursery weather, water, leaf-photo
triage, losses, delivery, staff, seeds/inputs and customer messages.

Hard safety line (never removed):
- Every function only plans, drafts, checks, alerts and records.
  ``executes``, ``sends``, ``spends`` and ``deletes`` are always False.
- Selling, buying inputs and sending a customer message only happen
  outside this module, by the owner, after explicit approval.  A draft
  is never permission.
- Stock never goes negative and a duplicate order is blocked.
- Weather is never invented: without an official source a report is
  unverified and must not be relayed as fact.
- A leaf photo never becomes a diagnosis and never prescribes a
  defensive/product: it suggests possibilities to discuss and calls
  the technician/agronomist, who decides.
- Credit (fiado) is recorded, never collected by this module.
- Staff planning never decides hiring or firing.
- Planting-calendar examples are declared illustrative structure only;
  real sowing/transplant dates come from the owner/technician and the
  local calendar, never invented agronomic data.
- Weapons, war and mass destruction are refused outright.
- No real personal data: customers/workers are codes/roles.

No network calls and no third-party dependencies.
"""

from __future__ import annotations

import math
import re
import unicodedata
from automation_decision import contains_term

_FORBIDDEN = (
    "weapon", "arma", "gun", "bomb", "bomba", "warfare", "guerra",
    "mass destruction", "destruicao em massa", "explosiv",
)


def _norm(text):
    text = unicodedata.normalize("NFKD", str(text or ""))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", text.lower()).strip()


def _forbidden(*texts):
    joined = " " + " ".join(_norm(_deobfuscate(t)) for t in texts) + " "
    return contains_term(joined, _FORBIDDEN)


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
           "deletes": False}
    out.update(extra)
    return _sanitize(out)


def _refused(detail="outside the project boundary"):
    return _result("refused", "refuse", detail)


# ---------------------------------------------------------------- sales
class NurserySales:
    """Stock by variety, price of the day and owner-approved orders."""

    def __init__(self):
        self.stock = {}
        self.price_of_day = {}
        self._order_ids = set()
        self.orders = []

    def set_stock(self, variety, quantity):
        if not _num(quantity) or quantity < 0:
            return _result("red", "stop", "invalid stock quantity")
        self.stock[str(variety)] = quantity
        return _result("green", "record_stock", variety=str(variety),
                       quantity=quantity)

    def set_price_of_day(self, variety, price):
        if not _num(price) or price < 0:
            return _result("red", "stop", "invalid price")
        self.price_of_day[str(variety)] = price
        return _result("green", "record_price", variety=str(variety),
                       price=price)

    def place_order(self, order_id, variety, quantity, channel="counter",
                    owner_approved=False):
        """Reserve stock only with owner approval; never oversell."""
        if _forbidden(variety, channel):
            return _refused()
        if order_id in self._order_ids:
            return _result("red", "block_duplicate",
                           "duplicate order blocked", order_id=order_id)
        if not _num(quantity) or quantity <= 0:
            return _result("red", "stop", "invalid order quantity")
        available = self.stock.get(str(variety), 0)
        if quantity > available:
            return _result("red", "stop",
                           "not enough stock; stock never goes negative",
                           variety=str(variety), available=available)
        price = self.price_of_day.get(str(variety))
        total = None if price is None else round(price * quantity, 2)
        if owner_approved is not True:
            return _result("yellow", "await_owner_approval",
                           "sale draft only; owner approves before selling",
                           order_id=order_id, variety=str(variety),
                           quantity=quantity, channel=channel, total=total)
        self._order_ids.add(order_id)
        self.stock[str(variety)] = available - quantity
        order = {"order_id": order_id, "variety": str(variety),
                 "quantity": quantity, "channel": channel, "total": total}
        self.orders.append(order)
        return _result("green", "order_recorded",
                       "recorded for the owner to complete the sale",
                       **order, stock_left=self.stock[str(variety)])

    def stock_report(self):
        return _result("green", "stock_report", stock=dict(self.stock),
                       price_of_day=dict(self.price_of_day),
                       orders=len(self.orders))


# ------------------------------------------------------- planting calendar
def planting_calendar(crop, region, entries=None):
    """Calendar structure; real dates come from owner/technician.

    ``entries``: optional list of {"stage": "sowing"|"transplant"|...,
    "when": "<owner-supplied date/text>"}.  Without entries only an
    illustrative template is returned, declared as such.
    """
    if _forbidden(crop, region):
        return _refused()
    if not entries:
        return _result(
            "yellow", "needs_local_calendar",
            "illustrative structure only; real sowing/transplant dates "
            "must come from the owner/technician and local calendar",
            crop=str(crop), region=str(region), illustrative=True,
            template=[{"stage": "sowing", "when": None},
                      {"stage": "transplant", "when": None},
                      {"stage": "harvest_window", "when": None}],
            reminders=[])
    reminders = []
    for e in entries:
        if not isinstance(e, dict) or not e.get("stage") or not e.get("when"):
            return _result("red", "stop", "calendar entry needs stage and when")
        reminders.append({"stage": str(e["stage"]), "when": str(e["when"]),
                          "reminder": f"{crop}: {e['stage']} ({e['when']})"})
    return _result("green", "calendar_plan", crop=str(crop),
                   region=str(region), illustrative=False,
                   reminders=reminders)


# ------------------------------------------------------------ weather
def nursery_weather_alert(kind, official_source=None, severity="moderate"):
    """Frost / extreme heat / strong wind, official source only."""
    kind = _norm(kind).replace(" ", "_")
    aliases = {"geada": "frost", "calor_extremo": "extreme_heat",
               "vento_forte": "strong_wind"}
    kind = aliases.get(kind, kind)
    if kind not in ("frost", "extreme_heat", "strong_wind"):
        return _result("yellow", "verify", "unknown weather kind",
                       kind=kind)
    if not official_source:
        return _result("yellow", "unverified",
                       "no official source: do not relay as fact",
                       kind=kind, relay_as_fact=False)
    if _norm(severity) in ("severe", "grave", "extreme", "extremo"):
        return _result("red", "protect_and_escalate",
                       "official severe alert: protect seedlings/fruit "
                       "and follow the official guidance",
                       kind=kind, source=str(official_source),
                       relay_as_fact=True)
    return _result("yellow", "prepare",
                   "official alert: prepare protection checklist",
                   kind=kind, source=str(official_source),
                   relay_as_fact=True)


# ---------------------------------------------------------------- water
def water_plan(level_percent, pump_ok=True, weekend=False):
    if not _num(level_percent) or not 0 <= level_percent <= 100:
        return _result("red", "stop", "invalid water level")
    if not pump_ok:
        return _result("red", "escalate",
                       "pump fault: call the responsible person/technician",
                       level_percent=level_percent)
    if level_percent < 15:
        return _result("red", "escalate",
                       "tank/cistern nearly empty: owner decides refill "
                       "and priority irrigation", level_percent=level_percent)
    if level_percent < 40 or weekend:
        return _result("yellow", "plan",
                       "plan weekend/priority watering and refill check",
                       level_percent=level_percent, weekend=bool(weekend))
    return _result("green", "ok", "water level comfortable",
                   level_percent=level_percent)


# ---------------------------------------------------------- leaf photo
def leaf_photo_triage(observations):
    """Suggest possibilities and call the technician; never diagnose."""
    obs = [str(o) for o in (observations or [])]
    if _forbidden(*obs):
        return _refused()
    if not obs:
        return _result("yellow", "needs_photo",
                       "send a clear leaf photo and describe what changed")
    return _result(
        "yellow", "call_technician",
        "possibilities to discuss with the technician/agronomist only; "
        "this is not a diagnosis and prescribes no product",
        observations=obs, diagnosis=None, prescribed_product=None,
        possible_categories=["pest", "disease", "nutrition", "water_stress",
                             "weather_damage"])


def diagnose_or_prescribe(*_args, **_kwargs):
    return _refused("diagnosis and defensive prescription are for the "
                    "technician/agronomist, never this module")


# ---------------------------------------------------------------- losses
class LossLedger:
    """Dead seedlings / spoiled fruit, and where the money leaks."""

    def __init__(self):
        self.records = []

    def record(self, kind, variety, quantity, cause="unknown"):
        if kind not in ("dead_seedling", "spoiled_fruit", "broken", "other"):
            return _result("red", "stop", "unknown loss kind")
        if not _num(quantity) or quantity <= 0:
            return _result("red", "stop", "invalid loss quantity")
        rec = {"kind": kind, "variety": str(variety),
               "quantity": quantity, "cause": str(cause)}
        self.records.append(rec)
        return _result("green", "loss_recorded", **rec)

    def report(self):
        by_variety, by_cause, total = {}, {}, 0
        for r in self.records:
            by_variety[r["variety"]] = by_variety.get(r["variety"], 0) + r["quantity"]
            by_cause[r["cause"]] = by_cause.get(r["cause"], 0) + r["quantity"]
            total += r["quantity"]
        worst = max(by_variety, key=by_variety.get) if by_variety else None
        return _result("green", "loss_report", total=total,
                       by_variety=by_variety, by_cause=by_cause,
                       biggest_loss_variety=worst)


# -------------------------------------------------------------- delivery
def delivery_plan(stops, crates_out=0, crates_returned=0, credit=None):
    """Fair/market route draft, returnable crates, recorded credit."""
    stops = [str(s) for s in (stops or [])]
    if _forbidden(*stops):
        return _refused()
    if not _num(crates_out) or not _num(crates_returned) \
            or crates_out < 0 or crates_returned < 0:
        return _result("red", "stop", "invalid crate counts")
    credit_records = []
    for c in (credit or []):
        if not isinstance(c, dict) or not _num(c.get("amount")) \
                or c["amount"] < 0:
            return _result("red", "stop", "invalid credit entry")
        credit_records.append({"customer_code": str(c.get("customer_code", "?")),
                               "amount": c["amount"]})
    # Returned more than went out is a counting discrepancy to check
    # with the owner -- pending crates never go negative.
    crates_pending = max(0, crates_out - crates_returned)
    crates_excess = max(0, crates_returned - crates_out)
    alerts = []
    if crates_excess:
        alerts.append(
            f"returned {crates_excess:g} more crate(s) than went "
            "out: owner recounts before recording; pending is 0, "
            "never negative")
    level = "yellow" if (crates_excess or not stops) else "green"
    return _result(
        level, "delivery_draft",
        "route draft for the owner/driver; credit recorded, never "
        "collected by this module",
        stops=stops, crates_pending=crates_pending,
        crates_excess_returned=crates_excess, alerts=alerts,
        credit=credit_records,
        credit_total=round(sum(c["amount"] for c in credit_records), 2),
        collects_credit=False, tracks_people=False)


# ----------------------------------------------------------------- staff
def staff_plan(workers, request="schedule"):
    """Schedule, daily rate and tasks; never hire/fire decisions."""
    if _norm(request) in ("hire", "fire", "contratar", "demitir",
                          "hiring", "firing"):
        return _refused("hiring/firing is the owner's decision")
    plan, total = [], 0.0
    for w in (workers or []):
        if not isinstance(w, dict) or not _num(w.get("daily_rate")) \
                or w["daily_rate"] < 0:
            return _result("red", "stop", "worker needs a valid daily rate")
        plan.append({"role": str(w.get("role", "worker")),
                     "daily_rate": w["daily_rate"],
                     "tasks": [str(t) for t in w.get("tasks", [])]})
        total += w["daily_rate"]
    return _result("green" if plan else "yellow", "staff_draft",
                   "schedule draft; owner confirms people and pay",
                   workers=plan, daily_cost_estimate=round(total, 2),
                   pays=False)


# ----------------------------------------------------------- seeds/inputs
def input_inventory(items, today=None, expiry_alert_days=7):
    """Validity, lot and low-stock alert; buying needs owner approval.

    ``days_to_expiry`` per item: negative means already expired
    (red), within ``expiry_alert_days`` warns before it expires.
    """
    if not _num(expiry_alert_days) or expiry_alert_days < 0:
        return _result("red", "stop", "invalid expiry alert window")
    alerts, level = [], "green"
    for it in (items or []):
        if not isinstance(it, dict) or not _num(it.get("quantity")) \
                or it["quantity"] < 0:
            return _result("red", "stop", "invalid input item")
        name = str(it.get("name", "?"))
        lot = str(it.get("lot", "?"))
        days = it.get("days_to_expiry")
        if days is not None and not _num(days):
            return _result("red", "stop",
                           "invalid days_to_expiry for input item")
        if it.get("expired") or (days is not None and days < 0):
            alerts.append({"name": name, "lot": lot,
                           "days_to_expiry": days,
                           "alert": "expired: do not use; owner/technician "
                                    "decides disposal"})
            level = "red"
        elif days is not None and days <= expiry_alert_days:
            alerts.append({"name": name, "lot": lot,
                           "days_to_expiry": days,
                           "alert": f"expiring in {days:g} day(s): "
                                    "owner/technician plans use or "
                                    "replacement before it expires"})
            if level == "green":
                level = "yellow"
        if _num(it.get("min_quantity")) \
                and it["quantity"] <= it["min_quantity"]:
            alerts.append({"name": name, "lot": lot,
                           "alert": "low stock: purchase draft for owner "
                                    "approval"})
            if level == "green":
                level = "yellow"
    return _result(level, "input_check", alerts=alerts,
                   purchase_requires_owner_approval=True, today=today)


# ------------------------------------------------------- customer message
def whatsapp_reply_draft(question, variety, available, price,
                         owner_approved=False):
    """Draft reply with price/availability; owner sends, never auto."""
    if _forbidden(question, variety):
        return _refused()
    if not _num(available) or available < 0 or not _num(price) or price < 0:
        return _result("red", "stop", "invalid availability or price")
    if available > 0:
        text = (f"Olá! Temos {variety} disponível ({available:g} un.) "
                f"a R$ {price:.2f}. Quer que eu separe pra você?")
    else:
        text = (f"Olá! No momento estamos sem {variety}. "
                f"Posso te avisar quando chegar?")
    return _result(
        "green" if owner_approved is True else "yellow",
        "reply_draft",
        "draft only: the owner reviews and sends; never sent alone "
        "by default",
        draft=text, ready_for_owner_to_send=owner_approved is True)
