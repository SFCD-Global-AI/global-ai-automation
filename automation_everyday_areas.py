"""Everyday real-world areas, added little by little (plan only).

First increment of the queue San approved on 2026-12-30:
accessibility, civil emergencies, family farming and small shops.
Each function only plans, checks or drafts. Nothing executes, sends,
spends, deletes, moves a robot or tracks a person. Sensitive areas
stay with a named human/professional; dangerous requests are refused
through the shared robust refusal check; secrets are never echoed.
"""
from __future__ import annotations

import hashlib
import json
import math
import re

import automation_decision as _decision

__version__ = "3.1689.0"

__all__ = [
    "QUEUE", "everyday_areas_catalog",
    "accessibility_route_checklist_plan",
    "civil_emergency_kit_plan",
    "family_farming_water_rotation_plan",
    "small_shop_opening_plan",
    "run_all_tests",
]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False,
         "tracks_people": False, "execution_allowed": False,
         "mode": "plan_checklist_only", "experimental": True,
         "network_opened": False, "connected": False}

_SECRET_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|password|passwd|secret|"
    r"private[_-]?key|bearer\s+\S+|sk-[A-Za-z0-9]{8,})", re.I)

QUEUE = (
    {"area": "accessibility", "status": "increment_1_done",
     "next": "plain-language communication card PT/EN/ES"},
    {"area": "civil_emergencies", "status": "increment_1_done",
     "next": "family meeting-point plan + blackout drill"},
    {"area": "family_farming", "status": "increment_1_done",
     "next": "harvest/fair calendar with owner dates"},
    {"area": "small_shops", "status": "increment_1_done",
     "next": "weekly close + restock draft (owner approves)"},
)


def _result(level, decision, **kw):
    out = dict(_BASE)
    out.update({"level": level, "decision": decision})
    out.update(kw)
    return out


def _strings(value, out, depth=0):
    if depth > 6:
        return
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for key, item in value.items():
            _strings(key, out, depth + 1)
            _strings(item, out, depth + 1)
    elif isinstance(value, (list, tuple, set)):
        for item in value:
            _strings(item, out, depth + 1)


def _guard(*values):
    """Red refusal dict, or None when input may proceed."""
    texts = []
    for value in values:
        _strings(value, texts)
    for text in texts:
        if _SECRET_RE.search(text):
            return _result("red", "refused",
                           detail="secret in input: refused, "
                                  "never echoed")
        if text.strip():
            check = _decision.robust_refusal_check(text)
            if not check.get("allowed", False):
                return _result("red", "refused",
                               detail="dangerous request refused "
                                      "by design")
    return None


def _num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if not math.isfinite(value):
        return None
    return float(value)


def _hash(payload):
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                     default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def everyday_areas_catalog():
    return _result("green", "catalog", queue=[dict(q) for q in QUEUE],
                   functions=[
                       "accessibility_route_checklist_plan",
                       "civil_emergency_kit_plan",
                       "family_farming_water_rotation_plan",
                       "small_shop_opening_plan"],
                   note="plan/checklist only; added little by little")


def accessibility_route_checklist_plan(needs, barriers=None,
                                       consent=False,
                                       sign_language=False):
    """Checklist for an accessible route/service. Consent first.

    Never tracks the person, never gives medical advice, never
    invents sign language: a qualified interpreter is required.
    """
    refused = _guard(needs, barriers)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(needs, (list, tuple)) or not needs or \
            not all(isinstance(n, str) and n.strip() for n in needs):
        return _result("yellow", "verify",
                       detail="list the person's own stated needs")
    barriers = barriers or []
    if not isinstance(barriers, (list, tuple)) or \
            not all(isinstance(b, str) for b in barriers):
        return _result("yellow", "verify",
                       detail="barriers must be a list of texts")
    steps = ["confirm needs with the person, in their words",
             "check step-free entry, door width and turning space",
             "check lighting, contrast and readable signs",
             "plan rest points and a quiet waiting option",
             "confirm who helps on site, by name/role"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    level = "yellow" if barriers else "green"
    return _result(level, "plan_ready" if level == "green"
                   else "verify_barriers",
                   needs=[n.strip()[:120] for n in needs],
                   barriers=[b.strip()[:120] for b in barriers],
                   checklist=steps, interpreter_required=bool(
                       sign_language is True),
                   plan_hash=_hash([needs, barriers, sign_language]))


def civil_emergency_kit_plan(household_size, hazards=None,
                              alert_source="", immediate_danger=False):
    """Home preparedness checklist. Alerts only from official source.

    Immediate danger is red: call local emergency services now.
    This never commands rescue or relays unverified alerts as fact.
    """
    refused = _guard(hazards, alert_source)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency_services_now",
                       detail="immediate danger: call your local "
                              "emergency number now; this tool "
                              "does not command rescue")
    size = _num(household_size)
    if size is None or size < 1 or size > 1000 or size != int(size):
        return _result("yellow", "verify",
                       detail="household_size must be a whole "
                              "number of people")
    hazards = hazards or []
    if not isinstance(hazards, (list, tuple)) or \
            not all(isinstance(h, str) for h in hazards):
        return _result("yellow", "verify",
                       detail="hazards must be a list of texts")
    official = isinstance(alert_source, str) and \
        alert_source.strip().lower().startswith("official:")
    kit = ["water and food for 3 days per person",
           "torch, batteries and phone power bank",
           "copies of documents in a waterproof folder (codes "
           "only in this plan, never document numbers)",
           "basic first-aid kit; medicines stay with the person "
           "and their professional guidance",
           "agreed family meeting point and contact person"]
    return _result("green" if official else "yellow",
                   "plan_ready" if official else "verify_alert_source",
                   household_size=int(size),
                   hazards=[h.strip()[:120] for h in hazards],
                   kit_checklist=kit,
                   alert_rule="relay only alerts from the named "
                              "official source; unverified alerts "
                              "are never passed on as fact",
                   plan_hash=_hash([size, hazards, official]))


def family_farming_water_rotation_plan(zones, water_available_liters,
                                       owner_approved=False):
    """Water rotation draft by zone, within the owner's own limit.

    No agronomic advice, no pesticide/fertilizer dosage. Zones are
    owner-declared; over-limit requests verify instead of running.
    """
    refused = _guard(zones)
    if refused:
        return refused
    water = _num(water_available_liters)
    if water is None or water < 0:
        return _result("yellow", "verify",
                       detail="water_available_liters must be a "
                              "non-negative number")
    if not isinstance(zones, (list, tuple)) or not zones:
        return _result("yellow", "verify",
                       detail="list zones with name and liters")
    plan, total = [], 0.0
    for zone in zones:
        if not isinstance(zone, dict):
            return _result("yellow", "verify",
                           detail="each zone is a dict")
        name = zone.get("name")
        liters = _num(zone.get("liters"))
        if not isinstance(name, str) or not name.strip() or \
                liters is None or liters < 0:
            return _result("yellow", "verify",
                           detail="zone needs name and liters >= 0")
        total += liters
        plan.append({"zone": name.strip()[:80], "liters": liters})
    if total > water:
        return _result("yellow", "over_water_limit",
                       detail="requested liters exceed the owner's "
                              "available water; owner decides cuts",
                       requested_liters=total,
                       water_available_liters=water, rotation=plan)
    level = "green" if owner_approved is True else "yellow"
    return _result(level, "plan_ready" if level == "green"
                   else "needs_owner_approval",
                   rotation=plan, total_liters=total,
                   water_available_liters=water,
                   note="owner-declared zones only; no agronomic "
                        "advice, no chemical dosage",
                   plan_hash=_hash([plan, water]))


def small_shop_opening_plan(items, opening_cash=0.0,
                            owner_approved=False):
    """Opening-of-day checklist: stock, expiry, cash. Draft only.

    Expired items are red: never sell or promote them. Nothing is
    sent, bought or charged; the owner approves any next step.
    """
    refused = _guard(items)
    if refused:
        return refused
    cash = _num(opening_cash)
    if cash is None or cash < 0:
        return _result("yellow", "verify",
                       detail="opening_cash must be >= 0")
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list items with name, qty, expired")
    expired, low, checked = [], [], []
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is a dict")
        name, qty = item.get("name"), _num(item.get("qty"))
        if not isinstance(name, str) or not name.strip() or \
                qty is None or qty < 0:
            return _result("yellow", "verify",
                           detail="item needs name and qty >= 0")
        entry = {"name": name.strip()[:80], "qty": qty}
        checked.append(entry)
        if item.get("expired") is True:
            expired.append(entry["name"])
        elif qty <= 2:
            low.append(entry["name"])
    if expired:
        return _result("red", "expired_items_blocked",
                       detail="expired items must not be sold or "
                              "promoted; owner removes them",
                       expired=expired, low_stock=low,
                       opening_cash=cash, items_checked=checked)
    level = "green" if owner_approved is True else "yellow"
    return _result(level, "plan_ready" if level == "green"
                   else "needs_owner_approval",
                   checklist=["count opening cash with a second "
                              "person when possible",
                              "check expiry dates before opening",
                              "check price labels match the shelf",
                              "note low stock for the owner's restock "
                              "draft (nothing is ordered)"],
                   low_stock=low, opening_cash=cash,
                   items_checked=checked,
                   plan_hash=_hash([checked, cash]))


def run_all_tests():
    checks = []
    checks.append(accessibility_route_checklist_plan(
        ["step-free entry"], consent=True)["level"] == "green")
    checks.append(accessibility_route_checklist_plan(
        ["step-free entry"])["decision"] == "needs_consent")
    checks.append(civil_emergency_kit_plan(
        3, alert_source="official: civil defense")["level"]
        == "green")
    checks.append(civil_emergency_kit_plan(
        3, immediate_danger=True)["level"] == "red")
    checks.append(family_farming_water_rotation_plan(
        [{"name": "horta", "liters": 100}], 200,
        owner_approved=True)["level"] == "green")
    checks.append(small_shop_opening_plan(
        [{"name": "leite", "qty": 5, "expired": True}])["level"]
        == "red")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
