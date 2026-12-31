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
from datetime import date

import automation_decision as _decision

__version__ = "3.1710.0"

__all__ = [
    "QUEUE", "everyday_areas_catalog",
    "accessibility_route_checklist_plan",
    "civil_emergency_kit_plan",
    "family_farming_water_rotation_plan",
    "small_shop_opening_plan",
    "communication_card_plan", "family_meeting_blackout_plan",
    "harvest_fair_calendar_plan", "small_shop_weekly_close_plan",
    "accessibility_service_desk_checklist_plan",
    "seasonal_hazard_review_plan",
    "seed_tool_inventory_draft_plan",
    "supplier_quote_comparison_draft_plan",
    "accessible_document_checklist_plan",
    "neighbour_checkin_plan",
    "tool_maintenance_reminder_draft_plan",
    "price_label_shelf_checklist_draft_plan",
    "accessible_form_support_checklist_plan",
    "community_cooling_warming_point_checklist_plan",
    "rainwater_tank_level_log_draft_plan",
    "delivery_receiving_checklist_draft_plan",
    "accessible_appointment_reminder_checklist_plan",
    "community_supply_point_checklist_plan",
    "compost_pile_observation_log_draft_plan",
    "returns_exchange_counter_checklist_draft_plan",
    "accessible_call_checklist_plan",
    "community_information_board_checklist_plan",
    "seed_germination_observation_log_draft_plan",
    "inventory_count_checklist_draft_plan",
    "accessible_public_transport_trip_checklist_plan",
    "community_charging_point_checklist_plan",
    "seed_storage_observation_log_draft_plan",
    "shop_window_display_checklist_draft_plan",
    "accessible_library_visit_checklist_plan",
    "community_water_point_checklist_plan",
    "tool_storage_observation_log_draft_plan",
    "cash_register_closing_checklist_draft_plan",
    "accessible_market_visit_checklist_plan",
    "community_shade_rest_point_checklist_plan",
    "fence_gate_observation_log_draft_plan",
    "shelf_restock_checklist_draft_plan",
    "accessible_park_visit_checklist_plan",
    "community_first_aid_point_checklist_plan",
    "irrigation_hose_observation_log_draft_plan",
    "customer_queue_checklist_draft_plan",
    "accessible_museum_visit_checklist_plan",
    "community_shelter_point_checklist_plan",
    "soil_moisture_observation_log_draft_plan",
    "opening_hours_sign_checklist_draft_plan",
    "accessible_beach_visit_checklist_plan",
    "community_sanitation_point_checklist_plan",
    "crop_row_observation_log_draft_plan",
    "storefront_cleaning_checklist_draft_plan",
    "accessible_theatre_visit_checklist_plan",
    "community_laundry_point_checklist_plan",
    "harvest_crate_observation_log_draft_plan",
    "shop_entrance_mat_checklist_draft_plan",
    "accessible_cinema_visit_checklist_plan",
    "community_shower_point_checklist_plan",
    "storage_bin_observation_log_draft_plan",
    "shop_doorway_lighting_checklist_draft_plan",
    "accessible_stadium_visit_checklist_plan",
    "community_handwashing_point_checklist_plan",
    "watering_can_observation_log_draft_plan",
    "shop_window_sign_checklist_draft_plan",
    "accessible_concert_visit_checklist_plan",
    "community_bicycle_repair_point_checklist_plan",
    "wheelbarrow_observation_log_draft_plan",
    "shop_counter_bell_checklist_draft_plan",
    "accessible_zoo_visit_checklist_plan",
    "community_tool_lending_point_checklist_plan",
    "hoe_observation_log_draft_plan",
    "shop_entrance_ramp_checklist_draft_plan",
    "accessible_aquarium_visit_checklist_plan",
    "community_seed_library_point_checklist_plan",
    "rake_observation_log_draft_plan",
    "shop_entrance_handrail_checklist_draft_plan",
    "accessible_botanical_garden_visit_checklist_plan",
    "community_book_exchange_point_checklist_plan",
    "shovel_observation_log_draft_plan",
    "shop_entrance_door_handle_checklist_draft_plan",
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
    {"area": "accessibility", "status": "increment_21_done",
     "next": "accessible planetarium visit checklist, consent"},
    {"area": "civil_emergencies", "status": "increment_21_done",
     "next": "community clothing exchange point checklist, official"},
    {"area": "family_farming", "status": "increment_21_done",
     "next": "garden fork observation log draft, owner"},
    {"area": "small_shops", "status": "increment_21_done",
     "next": "shop entrance step checklist draft, owner"},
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
                       "small_shop_opening_plan",
                       "communication_card_plan",
                       "family_meeting_blackout_plan",
                       "harvest_fair_calendar_plan",
                       "small_shop_weekly_close_plan",
                       "accessibility_service_desk_checklist_plan",
                       "seasonal_hazard_review_plan",
                       "seed_tool_inventory_draft_plan",
                       "supplier_quote_comparison_draft_plan",
                       "accessible_document_checklist_plan",
                       "neighbour_checkin_plan",
                       "tool_maintenance_reminder_draft_plan",
                       "price_label_shelf_checklist_draft_plan",
                       "accessible_form_support_checklist_plan",
                       "community_cooling_warming_point_checklist_plan",
                       "rainwater_tank_level_log_draft_plan",
                       "delivery_receiving_checklist_draft_plan",
                       "accessible_appointment_reminder_checklist_plan",
                       "community_supply_point_checklist_plan",
                       "compost_pile_observation_log_draft_plan",
                       "returns_exchange_counter_checklist_draft_plan",
                       "accessible_call_checklist_plan",
                       "community_information_board_checklist_plan",
                       "seed_germination_observation_log_draft_plan",
                       "inventory_count_checklist_draft_plan",
                       "accessible_public_transport_trip_checklist_plan",
                       "community_charging_point_checklist_plan",
                       "seed_storage_observation_log_draft_plan",
                       "shop_window_display_checklist_draft_plan",
                       "accessible_library_visit_checklist_plan",
                       "community_water_point_checklist_plan",
                       "tool_storage_observation_log_draft_plan",
                       "cash_register_closing_checklist_draft_plan",
                       "accessible_market_visit_checklist_plan",
                       "community_shade_rest_point_checklist_plan",
                       "fence_gate_observation_log_draft_plan",
                       "shelf_restock_checklist_draft_plan",
                       "accessible_park_visit_checklist_plan",
                       "community_first_aid_point_checklist_plan",
                       "irrigation_hose_observation_log_draft_plan",
                       "customer_queue_checklist_draft_plan",
                       "accessible_museum_visit_checklist_plan",
                       "community_shelter_point_checklist_plan",
                       "soil_moisture_observation_log_draft_plan",
                       "opening_hours_sign_checklist_draft_plan",
                       "accessible_beach_visit_checklist_plan",
                       "community_sanitation_point_checklist_plan",
                       "crop_row_observation_log_draft_plan",
                       "storefront_cleaning_checklist_draft_plan",
                       "accessible_theatre_visit_checklist_plan",
                       "community_laundry_point_checklist_plan",
                       "harvest_crate_observation_log_draft_plan",
                       "shop_entrance_mat_checklist_draft_plan",
                       "accessible_cinema_visit_checklist_plan",
                       "community_shower_point_checklist_plan",
                       "storage_bin_observation_log_draft_plan",
                       "shop_doorway_lighting_checklist_draft_plan",
                       "accessible_stadium_visit_checklist_plan",
                       "community_handwashing_point_checklist_plan",
                       "watering_can_observation_log_draft_plan",
                       "shop_window_sign_checklist_draft_plan",
                       "accessible_concert_visit_checklist_plan",
                       "community_bicycle_repair_point_checklist_plan",
                       "wheelbarrow_observation_log_draft_plan",
                       "shop_counter_bell_checklist_draft_plan",
                       "accessible_zoo_visit_checklist_plan",
                       "community_tool_lending_point_checklist_plan",
                       "hoe_observation_log_draft_plan",
                       "shop_entrance_ramp_checklist_draft_plan",
                       "accessible_aquarium_visit_checklist_plan",
                       "community_seed_library_point_checklist_plan",
                       "rake_observation_log_draft_plan",
                       "shop_entrance_handrail_checklist_draft_plan",
                       "accessible_botanical_garden_visit_checklist_plan",
                       "community_book_exchange_point_checklist_plan",
                       "shovel_observation_log_draft_plan",
                       "shop_entrance_door_handle_checklist_draft_plan"],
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


_CARD_PHRASES = {
    "pt": ["Por favor, fale devagar.", "Preciso de ajuda.",
           "Quero escrever ou apontar.", "Preciso de mais tempo.",
           "Pode repetir, por favor?", "Obrigado."],
    "en": ["Please speak slowly.", "I need help.",
           "I want to write or point.", "I need more time.",
           "Can you repeat that, please?", "Thank you."],
    "es": ["Por favor, hable despacio.", "Necesito ayuda.",
           "Quiero escribir o señalar.", "Necesito más tiempo.",
           "¿Puede repetirlo, por favor?", "Gracias."],
}


def communication_card_plan(language="pt", custom_phrases=None,
                            consent=False, sign_language=False):
    """Plain-language communication card PT/EN/ES. Consent first.

    Phrases are the person's own choice; no diagnosis, no medical
    advice, no tracking, and sign language is never invented.
    """
    refused = _guard(language, custom_phrases)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if language not in _CARD_PHRASES:
        return _result("yellow", "verify",
                       detail="language must be pt, en or es")
    custom = custom_phrases or []
    if not isinstance(custom, (list, tuple)) or len(custom) > 12 or \
            not all(isinstance(x, str) and 0 < len(x.strip()) <= 120
                    for x in custom):
        return _result("yellow", "verify",
                       detail="custom_phrases: up to 12 short texts")
    phrases = list(_CARD_PHRASES[language]) + \
        [x.strip() for x in custom]
    steps = ["show one phrase at a time, large and high contrast",
             "let the person point, write or use their own device",
             "confirm understanding before any service step"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    return _result("green", "plan_ready", language=language,
                   phrases=phrases, checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   native_review="card phrases are plain and short; "
                                 "local native review still welcome",
                   plan_hash=_hash([language, phrases]))


def family_meeting_blackout_plan(meeting_points, contact_roles=None,
                                 document_codes=None,
                                 immediate_danger=False):
    """Family meeting-point + blackout drill plan. Draft only.

    Document entries are codes/labels only, never document numbers.
    Immediate danger is red; rescue is never commanded here.
    """
    refused = _guard(meeting_points, contact_roles, document_codes)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency_services_now",
                       detail="immediate danger: call your local "
                              "emergency number now; this tool "
                              "does not command rescue")
    if not isinstance(meeting_points, (list, tuple)) or \
            not meeting_points or len(meeting_points) > 5 or \
            not all(isinstance(x, str) and x.strip()
                    for x in meeting_points):
        return _result("yellow", "verify",
                       detail="list 1-5 agreed meeting points")
    roles = contact_roles or []
    codes = document_codes or []
    if not isinstance(roles, (list, tuple)) or \
            not all(isinstance(x, str) and x.strip() for x in roles):
        return _result("yellow", "verify",
                       detail="contact_roles must be role labels")
    if not isinstance(codes, (list, tuple)) or \
            not all(isinstance(x, str) and x.strip() for x in codes):
        return _result("yellow", "verify",
                       detail="document_codes must be labels only")
    if any(len(re.sub(r"\D", "", x)) >= 7 for x in codes):
        return _result("red", "refused",
                       detail="document numbers are not accepted; "
                              "use labels/codes only, never echoed")
    level = "green" if len(meeting_points) >= 2 and roles else "yellow"
    return _result(level, "plan_ready" if level == "green"
                   else "verify_backup_point_and_contact",
                   meeting_points=[x.strip()[:120]
                                   for x in meeting_points],
                   contact_roles=[x.strip()[:80] for x in roles],
                   document_codes=[x.strip()[:40] for x in codes],
                   blackout_drill=[
                       "agree a main and a backup meeting point",
                       "keep torch, batteries and power bank ready",
                       "practice the drill in daylight first",
                       "check on neighbours only when safe",
                       "official alerts only; rumours are not fact"],
                   plan_hash=_hash([meeting_points, roles, codes]))


def harvest_fair_calendar_plan(entries, observations=None,
                               owner_approved=False):
    """Harvest/fair calendar from owner dates + observations only.

    Sorts and checks the owner's own entries. No agronomic advice,
    no weather prediction, no chemical dosage, nothing is booked.
    """
    refused = _guard(entries, observations)
    if refused:
        return refused
    if not isinstance(entries, (list, tuple)) or not entries:
        return _result("yellow", "verify",
                       detail="list entries with date, crop, kind")
    calendar = []
    for entry in entries:
        if not isinstance(entry, dict):
            return _result("yellow", "verify",
                           detail="each entry is a dict")
        raw, crop, kind = entry.get("date"), entry.get("crop"), \
            entry.get("kind")
        try:
            day = date.fromisoformat(raw) if isinstance(raw, str) \
                else None
        except ValueError:
            day = None
        if day is None or not isinstance(crop, str) or \
                not crop.strip() or kind not in ("harvest", "fair"):
            return _result("yellow", "verify",
                           detail="entry needs ISO date, crop and "
                                  "kind harvest/fair")
        calendar.append({"date": day.isoformat(),
                         "crop": crop.strip()[:80], "kind": kind})
    obs = observations or []
    if not isinstance(obs, (list, tuple)) or \
            not all(isinstance(x, dict) for x in obs):
        return _result("yellow", "verify",
                       detail="observations are owner notes (dicts)")
    notes = []
    for item in obs:
        note = item.get("note")
        if not isinstance(note, str) or not note.strip():
            return _result("yellow", "verify",
                           detail="observation needs a note")
        notes.append(note.strip()[:160])
    calendar.sort(key=lambda x: (x["date"], x["crop"], x["kind"]))
    level = "green" if owner_approved is True else "yellow"
    return _result(level, "plan_ready" if level == "green"
                   else "needs_owner_approval",
                   calendar=calendar, observations=notes,
                   note="owner dates/observations only; no agronomic "
                        "advice, forecast or dosage; nothing booked",
                   plan_hash=_hash([calendar, notes]))


def small_shop_weekly_close_plan(days, items=None,
                                 owner_approved=False):
    """Weekly close summary + restock draft. Owner approves.

    Totals the owner's own day figures, flags cash differences and
    expired stock. Nothing is ordered, sent, bought or charged.
    """
    refused = _guard(days, items)
    if refused:
        return refused
    if not isinstance(days, (list, tuple)) or not days or \
            len(days) > 7:
        return _result("yellow", "verify",
                       detail="list 1-7 days with sales and cash")
    total_sales = total_cash = 0.0
    checked = []
    for day in days:
        if not isinstance(day, dict):
            return _result("yellow", "verify",
                           detail="each day is a dict")
        sales, cash = _num(day.get("sales")), _num(day.get("cash"))
        label = day.get("day")
        if sales is None or cash is None or sales < 0 or cash < 0 or \
                not isinstance(label, str) or not label.strip():
            return _result("yellow", "verify",
                           detail="day needs label, sales >= 0, "
                                  "cash >= 0")
        total_sales += sales
        total_cash += cash
        checked.append({"day": label.strip()[:40], "sales": sales,
                        "cash": cash,
                        "difference": round(cash - sales, 2)})
    items = items or []
    if not isinstance(items, (list, tuple)):
        return _result("yellow", "verify", detail="items is a list")
    expired, restock = [], []
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is a dict")
        name, qty = item.get("name"), _num(item.get("qty"))
        target = _num(item.get("target", 0))
        if not isinstance(name, str) or not name.strip() or \
                qty is None or qty < 0 or target is None or target < 0:
            return _result("yellow", "verify",
                           detail="item needs name, qty, target >= 0")
        if item.get("expired") is True:
            expired.append(name.strip()[:80])
        elif qty < target:
            restock.append({"name": name.strip()[:80], "qty": qty,
                            "target": target,
                            "suggested": target - qty})
    if expired:
        return _result("red", "expired_items_blocked",
                       detail="expired items must not be sold or "
                              "promoted; owner removes them",
                       expired=expired, days_checked=checked,
                       total_sales=round(total_sales, 2),
                       total_cash=round(total_cash, 2))
    difference = round(total_cash - total_sales, 2)
    if difference != 0:
        level, decision = "yellow", "verify_cash_difference"
    elif owner_approved is True:
        level, decision = "green", "plan_ready"
    else:
        level, decision = "yellow", "needs_owner_approval"
    return _result(level, decision, days_checked=checked,
                   total_sales=round(total_sales, 2),
                   total_cash=round(total_cash, 2),
                   cash_difference=difference,
                   restock_draft=restock,
                   note="draft only: owner approves before any "
                        "order, message or payment",
                   plan_hash=_hash([checked, restock]))



def accessibility_service_desk_checklist_plan(
        service, needs, consent=False, sign_language=False,
        barriers=None, staff_role=""):
    """Service-desk accessibility checklist. Consent first.

    The person's own stated needs drive the plan. No tracking, no
    diagnosis or medical advice, no recording, and sign language is
    never invented: a qualified interpreter is required.
    """
    refused = _guard(service, needs, barriers, staff_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(service, str) or not service.strip():
        return _result("yellow", "verify",
                       detail="name the service in plain words")
    if not isinstance(needs, (list, tuple)) or not needs or \
            not all(isinstance(n, str) and n.strip() for n in needs):
        return _result("yellow", "verify",
                       detail="list the person's own stated needs")
    barriers = barriers or []
    if not isinstance(barriers, (list, tuple)) or \
            not all(isinstance(b, str) for b in barriers):
        return _result("yellow", "verify",
                       detail="barriers must be a list of texts")
    if not isinstance(staff_role, str):
        return _result("yellow", "verify",
                       detail="staff_role is a role label")
    steps = ["ask the person's preferred way to communicate",
             "offer seating, a quieter spot and extra time",
             "use plain language; offer large print when asked",
             "explain each step and the price before starting",
             "confirm understanding before any signature/payment",
             "feedback is optional and needs separate consent"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if barriers:
        level, decision = "yellow", "verify_barriers"
    elif not staff_role.strip():
        level, decision = "yellow", "verify_staff_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision,
                   service=service.strip()[:120],
                   needs=[n.strip()[:120] for n in needs],
                   barriers=[b.strip()[:120] for b in barriers],
                   staff_role=staff_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="consent-based checklist only; no tracking, "
                        "recording, diagnosis or medical advice",
                   plan_hash=_hash([service, needs, barriers,
                                    staff_role, sign_language]))


_SEASON_CHECKS = {
    "rainy": ["clear drains and gutters where safe",
              "keep documents and medicines dry and reachable"],
    "dry": ["store water safely, covered",
            "keep flammable material away from heat sources"],
    "cold": ["check blankets and safe heating with a professional",
             "protect exposed pipes where the owner knows how"],
    "heat": ["plan shade, water and rest for people and animals",
             "never leave a person or animal in a closed vehicle"],
    "storm": ["secure loose outdoor items when safe to do so",
              "stay away from windows during the storm"],
    "wildfire": ["follow official evacuation guidance only",
                 "keep the family meeting plan and kit ready"],
}


def seasonal_hazard_review_plan(season, hazards,
                                official_sources=None,
                                last_review_date=None,
                                review_date=None,
                                immediate_danger=False):
    """Seasonal hazard review from official sources. Draft only.

    No forecast is made and no alert is relayed as fact here.
    Immediate danger is red: call local emergency services now.
    """
    refused = _guard(season, hazards, official_sources)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency_services_now",
                       detail="immediate danger: call your local "
                              "emergency number now; this tool "
                              "does not command rescue")
    if season not in _SEASON_CHECKS:
        return _result("yellow", "verify",
                       detail="season must be rainy, dry, cold, "
                              "heat, storm or wildfire")
    if not isinstance(hazards, (list, tuple)) or not hazards or \
            not all(isinstance(h, str) and h.strip()
                    for h in hazards):
        return _result("yellow", "verify",
                       detail="list the hazards to review")
    sources = official_sources or []
    if not isinstance(sources, (list, tuple)) or \
            not all(isinstance(x, str) for x in sources):
        return _result("yellow", "verify",
                       detail="official_sources are text labels")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    parsed = {}
    for key, raw in (("last", last_review_date),
                     ("review", review_date)):
        if raw is None:
            parsed[key] = None
            continue
        try:
            parsed[key] = date.fromisoformat(raw) \
                if isinstance(raw, str) else None
        except ValueError:
            parsed[key] = None
        if parsed[key] is None:
            return _result("yellow", "verify",
                           detail="dates must be ISO YYYY-MM-DD")
    stale = bool(parsed["last"] and parsed["review"] and
                 (parsed["review"] - parsed["last"]).days > 180)
    if parsed["last"] and parsed["review"] and \
            parsed["review"] < parsed["last"]:
        return _result("yellow", "verify",
                       detail="review_date is before last review")
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif stale:
        level, decision = "yellow", "review_due"
    else:
        level, decision = "green", "plan_ready"
    next_review = None
    if parsed["review"]:
        from datetime import timedelta
        next_review = (parsed["review"] +
                       timedelta(days=90)).isoformat()
    return _result(level, decision, season=season,
                   hazards=[h.strip()[:120] for h in hazards],
                   official_sources=official,
                   unverified_source_count=len(sources) - len(official),
                   checklist=["check the named official source",
                              "review kit, meeting point and contacts",
                              ] + _SEASON_CHECKS[season] +
                             ["write what changed; owner decides"],
                   review_stale=stale,
                   next_review_suggested=next_review,
                   note="review checklist only; no forecast, and "
                        "unverified alerts are never fact",
                   plan_hash=_hash([season, hazards, official,
                                    last_review_date, review_date]))


def seed_tool_inventory_draft_plan(items, owner_approved=False):
    """Seed/tool inventory draft from owner-declared items.

    Counts and flags only: no planting or chemical advice, no
    dosage, and nothing is bought, sold or thrown away here.
    """
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list items with name, kind, qty")
    checked, expired, repair, low, unknown = [], [], [], [], []
    totals = {"seed": 0.0, "tool": 0.0}
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is a dict")
        name, kind = item.get("name"), item.get("kind")
        qty = _num(item.get("qty"))
        condition = item.get("condition", "ok")
        threshold = _num(item.get("low_threshold", 0))
        if not isinstance(name, str) or not name.strip() or \
                kind not in totals or qty is None or qty < 0 or \
                threshold is None or threshold < 0 or \
                condition not in ("ok", "needs_repair", "expired",
                                  "unknown"):
            return _result("yellow", "verify",
                           detail="item needs name, kind seed/tool, "
                                  "qty >= 0 and a known condition")
        entry = {"name": name.strip()[:80], "kind": kind,
                 "qty": qty, "condition": condition}
        checked.append(entry)
        totals[kind] += qty
        if condition == "expired":
            expired.append(entry["name"])
        elif condition == "needs_repair":
            repair.append(entry["name"])
        elif condition == "unknown":
            unknown.append(entry["name"])
        if qty <= threshold and condition == "ok":
            low.append(entry["name"])
    if expired:
        return _result("red", "expired_items_blocked",
                       detail="expired items are flagged for the "
                              "owner; not used, sold or promoted "
                              "from this draft",
                       expired=expired, needs_repair=repair,
                       inventory=checked, totals=totals)
    if repair or unknown:
        level, decision = "yellow", "verify_condition"
    elif owner_approved is True:
        level, decision = "green", "plan_ready"
    else:
        level, decision = "yellow", "needs_owner_approval"
    return _result(level, decision, inventory=checked,
                   totals=totals, needs_repair=repair,
                   unknown_condition=unknown, low_stock=low,
                   note="inventory draft only; no planting/chemical "
                        "advice or dosage; nothing bought or sold",
                   plan_hash=_hash([checked, totals]))


def supplier_quote_comparison_draft_plan(quotes, budget=None,
                                         owner_approved=False):
    """Supplier quote comparison draft. The owner decides.

    Supplier entries are labels only (no contact/personal data).
    Totals are arithmetic on owner-entered figures; cheapest is
    flagged, never chosen automatically. Nothing is ordered,
    messaged or paid from this draft.
    """
    refused = _guard(quotes)
    if refused:
        return refused
    limit = None
    if budget is not None:
        limit = _num(budget)
        if limit is None or limit < 0:
            return _result("yellow", "verify",
                           detail="budget must be >= 0")
    if not isinstance(quotes, (list, tuple)) or not quotes:
        return _result("yellow", "verify",
                       detail="list quotes to compare")
    compared, seen = [], set()
    for quote in quotes:
        if not isinstance(quote, dict):
            return _result("yellow", "verify",
                           detail="each quote is a dict")
        supplier, item = quote.get("supplier"), quote.get("item")
        price, qty = _num(quote.get("unit_price")), \
            _num(quote.get("qty"))
        freight = _num(quote.get("freight", 0))
        days = _num(quote.get("delivery_days", 0))
        if not isinstance(supplier, str) or not supplier.strip() or \
                not isinstance(item, str) or not item.strip() or \
                price is None or price < 0 or qty is None or \
                qty <= 0 or freight is None or freight < 0 or \
                days is None or days < 0:
            return _result("yellow", "verify",
                           detail="quote needs supplier label, item, "
                                  "unit_price >= 0, qty > 0")
        if "@" in supplier or \
                len(re.sub(r"\D", "", supplier)) >= 8:
            return _result("yellow", "verify_supplier_label",
                           detail="supplier is a label only; no "
                                  "contact or personal data")
        key = (supplier.strip().lower(), item.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_quote",
                           detail="same supplier and item twice; "
                                  "owner confirms which quote")
        seen.add(key)
        total = round(price * qty + freight, 2)
        compared.append({
            "supplier": supplier.strip()[:80],
            "item": item.strip()[:80], "unit_price": price,
            "qty": qty, "freight": freight,
            "delivery_days": days, "total": total,
            "over_budget": bool(limit is not None and
                                total > limit)})
    compared.sort(key=lambda q: (q["total"], q["delivery_days"],
                                 q["supplier"]))
    cheapest = compared[0]
    saving = round(compared[1]["total"] - cheapest["total"], 2) \
        if len(compared) > 1 else 0.0
    if cheapest["over_budget"]:
        level, decision = "yellow", "over_budget"
    elif owner_approved is True:
        level, decision = "green", "plan_ready"
    else:
        level, decision = "yellow", "needs_owner_approval"
    return _result(level, decision, quotes=compared,
                   cheapest_supplier=cheapest["supplier"],
                   cheapest_total=cheapest["total"],
                   saving_vs_next=saving, budget=limit,
                   note="comparison draft only; owner weighs quality, "
                        "warranty and delivery; nothing ordered, "
                        "messaged or paid",
                   plan_hash=_hash([compared, limit]))


_CONTACT_RE = re.compile(r"(@|\b\d{7,}\b|https?://)", re.I)


def accessible_document_checklist_plan(document_label, needs=None,
                                       consent=False,
                                       formats=None):
    """Checklist to make a document/letter accessible. Consent first.

    Plan only: never rewrites, sends or stores the document, never
    gives legal/medical advice. Labels only, no personal data.
    """
    refused = _guard(document_label, needs, formats)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(document_label, str) or \
            not document_label.strip() or \
            _CONTACT_RE.search(document_label):
        return _result("yellow", "verify_document_label",
                       detail="use a short label only; no contact "
                              "or document number")
    needs = needs or []
    formats = formats or []
    for value, name in ((needs, "needs"), (formats, "formats")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    steps = ["confirm needs with the person, in their words",
             "plain language: short sentences, one idea per line",
             "large readable type, strong contrast, wide spacing",
             "headings in reading order for screen readers",
             "describe images in words; never rely on colour alone",
             "offer the formats the person asked for, on request",
             "person checks the final version before any sending"]
    level = "green" if needs else "yellow"
    return _result(level, "plan_ready" if needs
                   else "verify_needs",
                   document=document_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   formats=[f.strip()[:60] for f in formats],
                   checklist=steps,
                   note="checklist only; document is not rewritten, "
                        "stored or sent; legal/medical content "
                        "stays with a qualified professional",
                   plan_hash=_hash([document_label, needs, formats]))


def neighbour_checkin_plan(neighbours, consent_all=False,
                           official_alert_source="",
                           immediate_danger=False):
    """Neighbour check-in plan during heat/flood/blackout.

    Every neighbour consents first; roles/labels only, no contact
    data, no tracking, no location. Alerts only from a named
    official source. Immediate danger: call local emergency.
    """
    refused = _guard(neighbours, official_alert_source)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if consent_all is not True:
        return _result("red", "needs_consent",
                       detail="each neighbour must agree first; "
                              "nothing is recorded or tracked")
    if not isinstance(neighbours, (list, tuple)) or not neighbours:
        return _result("yellow", "verify",
                       detail="list neighbour labels/roles")
    labels = []
    for entry in neighbours:
        label = entry.get("label") if isinstance(entry, dict) \
            else entry
        role = entry.get("role", "check-in") \
            if isinstance(entry, dict) else "check-in"
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(role, str) or not role.strip():
            return _result("yellow", "verify_neighbour_label",
                           detail="labels/roles only; no phone, "
                                  "address or document number")
        labels.append({"label": label.strip()[:60],
                       "role": role.strip()[:60]})
    source = official_alert_source.strip() \
        if isinstance(official_alert_source, str) else ""
    official = source.lower().startswith("official:")
    steps = ["agree check-in times and a knock/call signal",
             "share only official alerts, named as such",
             "if no answer and worry is real, call local "
             "emergency or a named family contact role",
             "never enter a home uninvited; never track anyone"]
    level = "green" if official else "yellow"
    return _result(level, "plan_ready" if official
                   else "verify_official_source",
                   neighbours=labels,
                   official_alert_source=source[:120] if official
                   else "",
                   checklist=steps,
                   note="plan only; nobody is contacted, tracked "
                        "or located by this tool",
                   plan_hash=_hash([labels, official]))


def tool_maintenance_reminder_draft_plan(tools, today=None,
                                         owner_approved=False):
    """Draft reminders from owner dates. No repair instructions.

    Overdue = yellow verify with the owner; nothing is booked,
    bought or sent. Dangerous repairs stay with a professional.
    """
    refused = _guard(tools)
    if refused:
        return refused
    if not isinstance(tools, (list, tuple)) or not tools:
        return _result("yellow", "verify",
                       detail="list tools with owner dates")
    try:
        today_d = date.fromisoformat(today) if today \
            else date.today()
    except (TypeError, ValueError):
        return _result("yellow", "verify",
                       detail="today must be YYYY-MM-DD")
    rows, overdue = [], []
    for tool in tools:
        if not isinstance(tool, dict):
            return _result("yellow", "verify",
                           detail="each tool is an object")
        name = tool.get("name")
        nxt = tool.get("next_due")
        if not isinstance(name, str) or not name.strip():
            return _result("yellow", "verify",
                           detail="each tool needs a name")
        try:
            due = date.fromisoformat(nxt)
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="next_due must be YYYY-MM-DD, "
                                  "set by the owner")
        days = (due - today_d).days
        status = "overdue" if days < 0 else \
            "due_soon" if days <= 14 else "scheduled"
        if days < 0:
            overdue.append(name.strip()[:80])
        rows.append({"name": name.strip()[:80],
                     "next_due": due.isoformat(),
                     "days_until": days, "status": status})
    rows.sort(key=lambda r: r["next_due"])
    if overdue:
        level, decision = "yellow", "verify_overdue"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, tools=rows, overdue=overdue,
                   note="reminder draft only; no repair advice, "
                        "nothing booked, bought or sent; powered/"
                        "sharp tool repair stays with a "
                        "professional",
                   plan_hash=_hash([rows, today_d.isoformat()]))


def price_label_shelf_checklist_draft_plan(items,
                                           owner_approved=False):
    """Shelf/price-label checklist draft for a small shop.

    Expired = red, never sell/promote. Label mismatch or missing
    label = yellow verify. Nothing is priced, printed or sent.
    """
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list shelf items")
    rows, expired, mismatch, missing = [], [], [], []
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        name = item.get("name")
        price = _num(item.get("price"))
        label = _num(item.get("label_price")) \
            if item.get("label_price") is not None else None
        qty = _num(item.get("qty", 0))
        if not isinstance(name, str) or not name.strip() or \
                price is None or price < 0 or qty is None or qty < 0:
            return _result("yellow", "verify",
                           detail="name, non-negative price and "
                                  "qty are required")
        is_expired = item.get("expired") is True
        if is_expired:
            expired.append(name.strip()[:80])
        if label is None:
            missing.append(name.strip()[:80])
        elif abs(label - price) > 0.005:
            mismatch.append(name.strip()[:80])
        rows.append({"name": name.strip()[:80], "price": price,
                     "label_price": label, "qty": qty,
                     "expired": is_expired})
    if expired:
        level, decision = "red", "expired_remove_from_shelf"
    elif mismatch:
        level, decision = "yellow", "verify_label_mismatch"
    elif missing:
        level, decision = "yellow", "verify_missing_label"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, items=rows, expired=expired,
                   label_mismatch=mismatch, missing_label=missing,
                   checklist=["label matches shelf price",
                              "expired items off the shelf, "
                              "never sold or promoted",
                              "heavy items low, clear walkway",
                              "owner checks before printing"],
                   note="checklist draft only; nothing priced, "
                        "printed, sold or sent",
                   plan_hash=_hash(rows))


_SENSITIVE_FIELD_RE = re.compile(
    r"(password|passwd|senha|pin\b|secret|token|"
    r"document number|numero do documento)", re.I)


def accessible_form_support_checklist_plan(
        form_label, fields=None, needs=None, consent=False,
        helper_role="", sign_language=False):
    """Checklist for supported form filling. Consent first.

    Field names only: answers are never collected, stored or
    submitted here. The person decides, reviews and signs; a
    helper only reads/writes what the person dictates. Secret
    fields (password/PIN) are entered by the person alone.
    Legal/medical content stays with a qualified professional.
    """
    refused = _guard(form_label, fields, needs, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(form_label, str) or not form_label.strip() \
            or _CONTACT_RE.search(form_label):
        return _result("yellow", "verify_form_label",
                       detail="use a short label only; no contact "
                              "or document number")
    fields = fields or []
    needs = needs or []
    for value, name in ((fields, "fields"), (needs, "needs")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if any(_CONTACT_RE.search(f) for f in fields):
        return _result("yellow", "verify_field_labels",
                       detail="field names only; never answers, "
                              "contacts or document numbers")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    sensitive = [f.strip()[:80] for f in fields
                 if _SENSITIVE_FIELD_RE.search(f)]
    steps = ["read each question aloud slowly, one at a time",
             "write only what the person dictates, in their words",
             "offer large print, extra time and breaks",
             "secret fields: the person types alone, helper "
             "looks away; never share passwords or PINs",
             "person reviews every answer before signing/sending",
             "submitting is the person's own decision and action"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if sensitive:
        level, decision = "yellow", "verify_sensitive_fields"
    elif not fields or not needs:
        level, decision = "yellow", "verify_fields_and_needs"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision,
                   form=form_label.strip()[:80],
                   fields=[f.strip()[:80] for f in fields],
                   needs=[n.strip()[:120] for n in needs],
                   sensitive_fields=sensitive,
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; answers are never "
                        "collected, stored or submitted; legal/"
                        "medical content stays with a qualified "
                        "professional",
                   plan_hash=_hash([form_label, fields, needs,
                                    helper_role, sign_language]))


def community_cooling_warming_point_checklist_plan(
        point_label, kind="cooling", official_sources=None,
        features=None, capacity=None, immediate_danger=False):
    """Community cooling/warming point checklist, official only.

    Opening, hours and alerts come only from a named official
    source. Nobody is registered, tracked or located here; no
    medical advice. Someone unwell: local emergency/professional.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    if kind not in ("cooling", "warming", "both"):
        return _result("yellow", "verify",
                       detail="kind must be cooling, warming or both")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    cap = None
    if capacity is not None:
        cap = _num(capacity)
        if cap is None or cap <= 0 or cap != int(cap):
            return _result("yellow", "verify",
                           detail="capacity must be a whole "
                                  "number of people")
        cap = int(cap)
    steps = ["confirm opening and hours with the named official "
             "source before telling anyone",
             "step-free entry, seating, drinking water, toilets",
             "shade/ventilation for cooling; safe heating checked "
             "by a professional for warming",
             "named volunteer roles; nobody is registered by name",
             "someone unwell: call local emergency/professional; "
             "no medical advice here",
             "share only official alerts, named as such"]
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   kind=kind, official_sources=official,
                   unverified_source_count=len(sources) - len(official),
                   features=[f.strip()[:80] for f in features],
                   capacity=cap, checklist=steps,
                   note="checklist only; opening/hours/alerts only "
                        "from the named official source; nobody "
                        "registered, tracked or located",
                   plan_hash=_hash([point_label, kind, official,
                                    features, cap]))


def rainwater_tank_level_log_draft_plan(
        readings, capacity_liters, owner_approved=False,
        low_threshold_percent=20):
    """Rainwater tank level log draft from owner readings.

    Arithmetic on owner-entered readings only: no water-safety or
    potability advice, no treatment dosage, nothing is pumped,
    bought or sent. Over-capacity readings verify with the owner.
    """
    refused = _guard(readings)
    if refused:
        return refused
    capacity = _num(capacity_liters)
    if capacity is None or capacity <= 0:
        return _result("yellow", "verify",
                       detail="capacity_liters must be > 0")
    threshold = _num(low_threshold_percent)
    if threshold is None or threshold < 0 or threshold > 100:
        return _result("yellow", "verify",
                       detail="low_threshold_percent must be 0-100")
    if not isinstance(readings, (list, tuple)) or not readings:
        return _result("yellow", "verify",
                       detail="list owner readings with date and "
                              "level")
    rows, seen_dates = [], set()
    for reading in readings:
        if not isinstance(reading, dict):
            return _result("yellow", "verify",
                           detail="each reading is an object")
        try:
            day = date.fromisoformat(reading.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        if day in seen_dates:
            return _result("yellow", "verify_duplicate_date",
                           detail="two readings on one date; owner "
                                  "confirms which one")
        seen_dates.add(day)
        liters = _num(reading.get("level_liters")) \
            if reading.get("level_liters") is not None else None
        percent = _num(reading.get("level_percent")) \
            if reading.get("level_percent") is not None else None
        if liters is None and percent is None:
            return _result("yellow", "verify",
                           detail="reading needs level_liters or "
                                  "level_percent")
        if liters is not None and liters < 0:
            return _result("yellow", "verify",
                           detail="level_liters must be >= 0")
        if percent is not None and not 0 <= percent <= 100:
            return _result("yellow", "verify",
                           detail="level_percent must be 0-100")
        if liters is None:
            liters = round(capacity * percent / 100.0, 2)
        if percent is None:
            percent = round(liters / capacity * 100.0, 2)
        rows.append({"date": day.isoformat(),
                     "level_liters": round(liters, 2),
                     "level_percent": round(percent, 2),
                     "over_capacity": liters > capacity})
    rows.sort(key=lambda r: r["date"])
    latest = rows[-1]
    change = round(latest["level_liters"] -
                   rows[0]["level_liters"], 2) if len(rows) > 1 else 0.0
    low = latest["level_percent"] <= threshold
    if any(r["over_capacity"] for r in rows):
        level, decision = "yellow", "verify_over_capacity"
    elif low:
        level, decision = "yellow", "verify_low_level"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, readings=rows,
                   capacity_liters=capacity,
                   latest=latest, change_liters=change,
                   low_level=low,
                   low_threshold_percent=threshold,
                   note="log draft only; owner readings; no water-"
                        "safety/potability advice or treatment "
                        "dosage; nothing pumped, bought or sent",
                   plan_hash=_hash([rows, capacity, threshold]))


def delivery_receiving_checklist_draft_plan(
        items, supplier_label="", owner_approved=False):
    """Delivery receiving checklist draft. Owner approves.

    Compares owner-entered expected vs received quantities.
    Expired = red, never sell/promote. Shortage, overage or
    damage verify before the owner signs or pays anything;
    nothing is signed, paid, sent or ordered here.
    """
    refused = _guard(items, supplier_label)
    if refused:
        return refused
    if not isinstance(supplier_label, str) or \
            _CONTACT_RE.search(supplier_label):
        return _result("yellow", "verify_supplier_label",
                       detail="supplier is a label only; no "
                              "contact or personal data")
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list delivered items")
    rows, expired, shortage, overage, damaged = [], [], [], [], []
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        name = item.get("name")
        expected = _num(item.get("expected_qty"))
        received = _num(item.get("received_qty"))
        if not isinstance(name, str) or not name.strip() or \
                expected is None or expected < 0 or \
                received is None or received < 0:
            return _result("yellow", "verify",
                           detail="name, expected_qty and "
                                  "received_qty >= 0 required")
        is_expired = item.get("expired") is True
        is_damaged = item.get("damaged") is True
        label = name.strip()[:80]
        if is_expired:
            expired.append(label)
        if received < expected:
            shortage.append(label)
        elif received > expected:
            overage.append(label)
        if is_damaged:
            damaged.append(label)
        rows.append({"name": label, "expected_qty": expected,
                     "received_qty": received,
                     "difference": received - expected,
                     "expired": is_expired, "damaged": is_damaged})
    if expired:
        level, decision = "red", "expired_refuse_delivery"
    elif shortage or overage or damaged:
        level, decision = "yellow", "verify_delivery_difference"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, items=rows, expired=expired,
                   shortage=shortage, overage=overage,
                   damaged=damaged,
                   supplier=supplier_label.strip()[:80],
                   checklist=["count boxes against the order list",
                              "check expiry dates and damage "
                              "before accepting",
                              "note differences in writing for "
                              "the owner",
                              "owner approves before signing or "
                              "paying anything"],
                   note="checklist draft only; nothing signed, "
                        "paid, sent or ordered",
                   plan_hash=_hash([rows, supplier_label]))


def accessible_appointment_reminder_checklist_plan(
        appointment_label, appointment_date, needs=None,
        formats=None, consent=False, helper_role="",
        sign_language=False, today=None):
    """Accessible appointment reminder checklist. Consent first.

    Reminder draft only: nothing is scheduled, sent or recorded
    here, and no medical/legal advice is given. Labels only; the
    person confirms date, place and what to bring themselves.
    """
    refused = _guard(appointment_label, appointment_date, needs,
                     formats, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(appointment_label, str) or \
            not appointment_label.strip() or \
            _CONTACT_RE.search(appointment_label):
        return _result("yellow", "verify_appointment_label",
                       detail="use a short label only; no contact "
                              "or document number")
    try:
        day = date.fromisoformat(appointment_date)
        today_d = date.fromisoformat(today) if today \
            else date.today()
    except (TypeError, ValueError):
        return _result("yellow", "verify",
                       detail="dates must be YYYY-MM-DD")
    needs = needs or []
    formats = formats or []
    for value, name in ((needs, "needs"), (formats, "formats")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person confirms date, time and place in their "
             "own words",
             "reminder in the format the person chose (large "
             "print, audio note, plain text)",
             "list what to bring, checked by the person",
             "plan accessible route, rest points and arrival "
             "with spare time",
             "person decides whether any reminder is sent, "
             "and to whom"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if day < today_d:
        level, decision = "yellow", "verify_past_date"
    elif not needs or not formats:
        level, decision = "yellow", "verify_needs_and_formats"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision,
                   appointment=appointment_label.strip()[:80],
                   appointment_date=day.isoformat(),
                   days_until=(day - today_d).days,
                   needs=[n.strip()[:120] for n in needs],
                   formats=[f.strip()[:80] for f in formats],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist draft only; nothing scheduled, "
                        "sent or recorded; no medical/legal "
                        "advice",
                   plan_hash=_hash([appointment_label,
                                    day.isoformat(), needs,
                                    formats, helper_role,
                                    sign_language]))


def community_supply_point_checklist_plan(
        point_label, supplies=None, official_sources=None,
        features=None, immediate_danger=False):
    """Community supply point checklist, official sources only.

    Opening, hours and distribution rules come only from a named
    official source; eligibility is never decided here. Nobody is
    registered, tracked or located. Expired supplies are red and
    must never be distributed.
    """
    refused = _guard(point_label, supplies, official_sources,
                     features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    supplies = supplies or []
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(supplies, (list, tuple)):
        return _result("yellow", "verify",
                       detail="supplies must be a list")
    rows, expired, empty = [], [], []
    for item in supplies:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each supply is an object")
        name = item.get("name")
        qty = _num(item.get("qty"))
        if not isinstance(name, str) or not name.strip() or \
                qty is None or qty < 0:
            return _result("yellow", "verify",
                           detail="name and qty >= 0 required")
        label = name.strip()[:80]
        is_expired = item.get("expired") is True
        if is_expired:
            expired.append(label)
        if qty == 0:
            empty.append(label)
        rows.append({"name": label, "qty": qty,
                     "expired": is_expired})
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["confirm opening, hours and distribution rules "
             "with the named official source before telling "
             "anyone",
             "step-free entry, clear queue, seating and water",
             "expired supplies separated, never distributed",
             "named volunteer roles; nobody is registered by "
             "name here",
             "share only official alerts, named as such"]
    if expired:
        level, decision = "red", "expired_never_distribute"
    elif not official:
        level, decision = "yellow", "verify_official_source"
    elif not rows or not features:
        level, decision = "yellow", "verify_supplies_and_features"
    elif empty:
        level, decision = "yellow", "verify_empty_supplies"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   supplies=rows, expired=expired, empty=empty,
                   official_sources=official,
                   unverified_source_count=len(sources) - len(official),
                   features=[f.strip()[:80] for f in features],
                   checklist=steps,
                   note="checklist only; opening/hours/rules only "
                        "from the named official source; "
                        "eligibility never decided here; nobody "
                        "registered, tracked or located",
                   plan_hash=_hash([point_label, rows, official,
                                    features]))


def compost_pile_observation_log_draft_plan(
        observations, owner_approved=False,
        temperature_alert_c=None):
    """Compost pile observation log draft from owner notes.

    Records owner-entered observations only: no agronomic advice,
    no turning/watering instruction, no dosage. A temperature
    above the owner's own alert threshold only flags verify with
    the owner; nothing is moved, bought or sent.
    """
    refused = _guard(observations)
    if refused:
        return refused
    threshold = None
    if temperature_alert_c is not None:
        threshold = _num(temperature_alert_c)
        if threshold is None:
            return _result("yellow", "verify",
                           detail="temperature_alert_c must be "
                                  "a number set by the owner")
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date "
                              "and note")
    rows, seen_dates = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        if day in seen_dates:
            return _result("yellow", "verify_duplicate_date",
                           detail="two observations on one date; "
                                  "owner confirms which one")
        seen_dates.add(day)
        note = obs.get("note")
        if not isinstance(note, str) or not note.strip() or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_note",
                           detail="short owner note only; no "
                                  "contact or personal data")
        temp = _num(obs.get("temperature_c")) \
            if obs.get("temperature_c") is not None else None
        if obs.get("temperature_c") is not None and temp is None:
            return _result("yellow", "verify",
                           detail="temperature_c must be a number")
        rows.append({"date": day.isoformat(),
                     "note": note.strip()[:160],
                     "temperature_c": temp,
                     "above_owner_threshold": bool(
                         threshold is not None and temp is not None
                         and temp > threshold)})
    rows.sort(key=lambda r: r["date"])
    temps = [r["temperature_c"] for r in rows
             if r["temperature_c"] is not None]
    above = [r["date"] for r in rows
             if r["above_owner_threshold"]]
    if above:
        level, decision = "yellow", "verify_temperature"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   temperature_min=min(temps) if temps else None,
                   temperature_max=max(temps) if temps else None,
                   above_threshold_dates=above,
                   temperature_alert_c=threshold,
                   note="log draft only; owner observations; no "
                        "agronomic advice, instruction or dosage; "
                        "nothing moved, bought or sent",
                   plan_hash=_hash([rows, threshold]))


def returns_exchange_counter_checklist_draft_plan(
        items, owner_approved=False):
    """Returns/exchange counter checklist draft. Owner approves.

    Labels only: no customer contact or document data. Expired
    items are red and never go back on sale; damaged, unknown
    condition or missing receipt label verify with the owner
    before any refund, exchange or repair decision. Nothing is
    refunded, exchanged, paid or sent here.
    """
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list returned items")
    rows, expired, damaged, unknown, no_receipt = [], [], [], [], []
    by_action = {}
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        name = item.get("name")
        qty = _num(item.get("qty", 1))
        condition = item.get("condition", "unknown")
        action = item.get("requested_action", "unknown")
        receipt = item.get("receipt_label", "")
        if not isinstance(name, str) or not name.strip() or \
                qty is None or qty <= 0:
            return _result("yellow", "verify",
                           detail="name and qty > 0 required")
        if condition not in ("sealed", "opened", "damaged",
                             "expired", "unknown"):
            return _result("yellow", "verify",
                           detail="condition must be sealed, "
                                  "opened, damaged, expired or "
                                  "unknown")
        if action not in ("refund", "exchange", "repair",
                          "unknown"):
            return _result("yellow", "verify",
                           detail="requested_action must be "
                                  "refund, exchange, repair or "
                                  "unknown")
        if not isinstance(receipt, str) or \
                _CONTACT_RE.search(receipt):
            return _result("yellow", "verify_receipt_label",
                           detail="receipt is a short label only; "
                                  "no contact or document number")
        label = name.strip()[:80]
        if condition == "expired":
            expired.append(label)
        elif condition == "damaged":
            damaged.append(label)
        elif condition == "unknown":
            unknown.append(label)
        if not receipt.strip():
            no_receipt.append(label)
        by_action[action] = by_action.get(action, 0) + qty
        rows.append({"name": label, "qty": qty,
                     "condition": condition,
                     "requested_action": action,
                     "receipt_label": receipt.strip()[:80]})
    if expired:
        level, decision = "red", "expired_never_resell"
    elif damaged or unknown or no_receipt:
        level, decision = "yellow", "verify_return_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, items=rows, expired=expired,
                   damaged=damaged, unknown_condition=unknown,
                   missing_receipt_label=no_receipt,
                   qty_by_requested_action=by_action,
                   checklist=["check item, quantity and receipt "
                              "label with the customer",
                              "expired/damaged items separated, "
                              "never back on sale",
                              "owner decides refund, exchange or "
                              "repair; counter never promises",
                              "note the decision in writing for "
                              "the owner"],
                   note="checklist draft only; nothing refunded, "
                        "exchanged, paid or sent; labels only",
                   plan_hash=_hash(rows))


def accessible_call_checklist_plan(
        call_label, mode="video", needs=None, supports=None,
        consent=False, helper_role="", sign_language=False,
        recording_requested=False):
    """Accessible phone/video call checklist. Consent first.

    Checklist only: no call is placed, joined, recorded or
    transcribed here. Labels only, never a number or meeting
    link. Recording is never decided here: every participant
    must agree first, with the person in control.
    """
    refused = _guard(call_label, mode, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(call_label, str) or not call_label.strip() \
            or _CONTACT_RE.search(call_label):
        return _result("yellow", "verify_call_label",
                       detail="use a short label only; no number, "
                              "link or contact data")
    if mode not in ("phone", "video"):
        return _result("yellow", "verify",
                       detail="mode must be phone or video")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses phone or video, time and who joins",
             "test sound, captions and volume before the call, "
             "with the person",
             "quiet, well-lit place; camera framing checked by "
             "the person (video)",
             "one speaker at a time; key points repeated in "
             "plain language",
             "person can pause or end the call at any time"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if recording_requested is True:
        steps.append("recording only if every participant "
                     "agrees first; never recorded here")
        level, decision = "yellow", "verify_recording_consent_all"
    elif not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, call=call_label.strip()[:80],
                   mode=mode,
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   recording_requested=bool(
                       recording_requested is True),
                   note="checklist only; no call placed, joined, "
                        "recorded or transcribed; labels only",
                   plan_hash=_hash([call_label, mode, needs,
                                    supports, helper_role,
                                    sign_language,
                                    recording_requested]))


def community_information_board_checklist_plan(
        board_label, notices=None, official_sources=None,
        features=None, immediate_danger=False, today=None):
    """Community information board checklist, official only.

    Every notice shown as fact must name an official source
    (official: ...); unverified notices verify and are never
    relayed as fact. Expired notices verify for removal by the
    named volunteer. Nobody is registered, tracked or located.
    """
    refused = _guard(board_label, notices, official_sources,
                     features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(board_label, str) or not board_label.strip() \
            or _CONTACT_RE.search(board_label):
        return _result("yellow", "verify_board_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    try:
        today_d = date.fromisoformat(today) if today \
            else date.today()
    except (TypeError, ValueError):
        return _result("yellow", "verify",
                       detail="today must be YYYY-MM-DD")
    notices = notices or []
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(notices, (list, tuple)):
        return _result("yellow", "verify",
                       detail="notices must be a list")
    rows, unverified, expired = [], [], []
    for item in notices:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each notice is an object")
        title = item.get("title")
        source = item.get("source", "")
        if not isinstance(title, str) or not title.strip() or \
                _CONTACT_RE.search(title) or \
                not isinstance(source, str):
            return _result("yellow", "verify_notice",
                           detail="notice title is a short label; "
                                  "no contact or personal data")
        valid_until = item.get("valid_until")
        until = None
        if valid_until is not None:
            try:
                until = date.fromisoformat(valid_until)
            except (TypeError, ValueError):
                return _result("yellow", "verify",
                               detail="valid_until must be "
                                      "YYYY-MM-DD")
        label = title.strip()[:80]
        is_official = source.strip().lower().startswith(
            "official:")
        is_expired = bool(until is not None and until < today_d)
        if not is_official:
            unverified.append(label)
        if is_expired:
            expired.append(label)
        rows.append({"title": label,
                     "official_source": source.strip()[:120]
                     if is_official else "",
                     "valid_until": until.isoformat()
                     if until else None,
                     "expired": is_expired})
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["named volunteer checks each notice against the "
             "named official source before posting",
             "large print, plain language, date on every notice",
             "expired notices removed by the volunteer; "
             "unverified alerts never posted as fact",
             "board at step-free height with clear space in "
             "front",
             "nobody is registered by name on the board"]
    if expired:
        level, decision = "yellow", "verify_expired_notices"
    elif unverified or not official:
        level, decision = "yellow", "verify_official_source"
    elif not rows or not features:
        level, decision = "yellow", "verify_notices_and_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, board=board_label.strip()[:80],
                   notices=rows, unverified=unverified,
                   expired=expired, official_sources=official,
                   features=[f.strip()[:80] for f in features],
                   checklist=steps,
                   note="checklist only; notices as fact only "
                        "from a named official source; nobody "
                        "registered, tracked or located",
                   plan_hash=_hash([board_label, rows, official,
                                    features]))


def seed_germination_observation_log_draft_plan(
        observations, owner_approved=False):
    """Seed germination observation log draft from owner notes.

    Records owner-entered counts only: no planting advice, no
    treatment instruction, no dosage. Sprouted above sown
    verifies with the owner; nothing is planted, bought or sent.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date, "
                              "seed label, sown and sprouted")
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        label = obs.get("seed_label")
        note = obs.get("note", "")
        sown = _num(obs.get("sown"))
        sprouted = _num(obs.get("sprouted"))
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_seed_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if sown is None or sprouted is None or sown <= 0 or \
                sprouted < 0:
            return _result("yellow", "verify",
                           detail="sown > 0 and sprouted >= 0 "
                                  "required")
        key = (day, label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two observations for one seed "
                                  "label on one date; owner "
                                  "confirms which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "seed_label": label.strip()[:80],
                     "sown": sown, "sprouted": sprouted,
                     "note": note.strip()[:160],
                     "rate_percent": round(
                         100.0 * sprouted / sown, 1)
                     if sprouted <= sown else None})
    rows.sort(key=lambda r: (r["date"], r["seed_label"]))
    over = [r["seed_label"] for r in rows
            if r["sprouted"] > r["sown"]]
    total_sown = sum(r["sown"] for r in rows)
    total_sprouted = sum(r["sprouted"] for r in rows)
    if over:
        level, decision = "yellow", "verify_counts"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   total_sown=total_sown,
                   total_sprouted=total_sprouted,
                   overall_rate_percent=round(
                       100.0 * total_sprouted / total_sown, 1)
                   if not over else None,
                   sprouted_above_sown=over,
                   note="log draft only; owner counts; no "
                        "planting advice, instruction or dosage; "
                        "nothing planted, bought or sent",
                   plan_hash=_hash(rows))


def inventory_count_checklist_draft_plan(
        items, owner_approved=False):
    """Inventory count checklist draft. Owner approves.

    Expected versus counted quantities only: shortages,
    overages and duplicates verify with the owner; expired
    items are red and never go back on sale. Nothing is
    ordered, adjusted, paid or sent here.
    """
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list items to count")
    rows, expired, shortage, overage, duplicates = [], [], [], [], []
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        name = item.get("name")
        expected = _num(item.get("expected_qty"))
        counted = _num(item.get("counted_qty"))
        location = item.get("location_label", "")
        if not isinstance(name, str) or not name.strip() or \
                expected is None or counted is None or \
                expected < 0 or counted < 0:
            return _result("yellow", "verify",
                           detail="name, expected_qty >= 0 and "
                                  "counted_qty >= 0 required")
        if not isinstance(location, str) or \
                _CONTACT_RE.search(location):
            return _result("yellow", "verify_location_label",
                           detail="location is a short label only")
        label = name.strip()[:80]
        key = (label.lower(), location.strip().lower())
        if key in seen:
            duplicates.append(label)
        seen.add(key)
        is_expired = item.get("expired") is True
        if is_expired:
            expired.append(label)
        if counted < expected:
            shortage.append(label)
        elif counted > expected:
            overage.append(label)
        rows.append({"name": label, "expected_qty": expected,
                     "counted_qty": counted,
                     "difference": counted - expected,
                     "location_label": location.strip()[:80],
                     "expired": is_expired})
    if expired:
        level, decision = "red", "expired_never_sell"
    elif shortage or overage or duplicates:
        level, decision = "yellow", "verify_count_difference"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, items=rows, expired=expired,
                   shortage=shortage, overage=overage,
                   duplicates=duplicates,
                   total_expected=sum(r["expected_qty"]
                                      for r in rows),
                   total_counted=sum(r["counted_qty"]
                                     for r in rows),
                   checklist=["count in pairs, shelf by shelf, "
                              "without moving expired stock "
                              "back on sale",
                              "recount every difference with the "
                              "owner before adjusting anything",
                              "owner approves any stock adjustment, "
                              "order or write-off",
                              "note the final count in writing for "
                              "the owner"],
                   note="checklist draft only; nothing ordered, "
                        "adjusted, paid or sent",
                   plan_hash=_hash(rows))


def accessible_public_transport_trip_checklist_plan(
        trip_label, mode="bus", needs=None, supports=None,
        consent=False, helper_role="", sign_language=False):
    """Accessible public transport trip checklist. Consent first.

    Checklist only: no ticket is bought, no assistance is booked,
    nobody is tracked or located. Labels only, never an address,
    card number or live location. The person chooses the trip and
    confirms accessibility with the official operator channel.
    """
    refused = _guard(trip_label, mode, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(trip_label, str) or not trip_label.strip() \
            or _CONTACT_RE.search(trip_label):
        return _result("yellow", "verify_trip_label",
                       detail="use a short label only; no address, "
                              "card or contact data")
    if mode not in ("bus", "metro", "train", "ferry", "tram"):
        return _result("yellow", "verify",
                       detail="mode must be bus, metro, train, "
                              "ferry or tram")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses route, time and who comes along",
             "confirm step-free boarding, lift/ramp and priority "
             "space with the official operator channel first",
             "plan extra time for boarding and transfers; "
             "identify a step-free alternative stop",
             "ticket/card stays with the person; nothing is "
             "bought or booked here",
             "person can pause, change or cancel the trip at "
             "any time; nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, trip=trip_label.strip()[:80],
                   mode=mode,
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; no ticket bought, no "
                        "assistance booked, nobody tracked or "
                        "located; labels only",
                   plan_hash=_hash([trip_label, mode, needs,
                                    supports, helper_role,
                                    sign_language]))


def community_charging_point_checklist_plan(
        point_label, outlets_total=None, outlets_working=None,
        damaged_outlets=0, official_sources=None, features=None,
        immediate_danger=False):
    """Community charging point checklist, official sources only.

    Opening, hours and use rules come only from a named official
    source (official: ...). Damaged outlets verify and stay out of
    use until a qualified person checks them; nobody is registered,
    tracked or located; no device is charged or handled here.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    total = _num(outlets_total)
    working = _num(outlets_working)
    damaged = _num(damaged_outlets)
    if total is None or working is None or damaged is None or \
            total <= 0 or working < 0 or damaged < 0 or \
            working > total or damaged > total:
        return _result("yellow", "verify_outlets",
                       detail="outlets_total > 0 and working/"
                              "damaged within the total required")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours and use rules only from the named "
             "official source",
             "damaged outlets marked out of use until a qualified "
             "person checks them; never improvise wiring",
             "step-free access, seating and clear queue space",
             "people keep their own devices and cables; nothing "
             "is registered by name",
             "named volunteer reports faults through the "
             "official channel"]
    if damaged > 0:
        level, decision = "yellow", "verify_damaged_outlets"
    elif not official:
        level, decision = "yellow", "verify_official_source"
    elif working == 0:
        level, decision = "yellow", "verify_no_working_outlets"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   outlets_total=total, outlets_working=working,
                   damaged_outlets=damaged,
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "nobody registered, tracked or located; "
                        "no device charged or handled here",
                   plan_hash=_hash([point_label, total, working,
                                    damaged, official, features]))


def seed_storage_observation_log_draft_plan(
        observations, owner_approved=False,
        humidity_alert_percent=None):
    """Seed storage observation log draft from owner notes.

    Records owner-entered observations only: no storage, treatment
    or planting advice, no instruction, no dosage. Humidity above
    the owner's own threshold verifies; duplicate date/label
    verifies; nothing is moved, treated, bought or sent.
    """
    refused = _guard(observations)
    if refused:
        return refused
    threshold = None
    if humidity_alert_percent is not None:
        threshold = _num(humidity_alert_percent)
        if threshold is None or not 0 <= threshold <= 100:
            return _result("yellow", "verify",
                           detail="humidity_alert_percent must "
                                  "be 0..100")
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date "
                              "and seed label")
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        label = obs.get("seed_label")
        note = obs.get("note", "")
        container = obs.get("container_label", "")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note) or \
                not isinstance(container, str) or \
                _CONTACT_RE.search(container):
            return _result("yellow", "verify_seed_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        humidity = obs.get("humidity_percent")
        if humidity is not None:
            humidity = _num(humidity)
            if humidity is None or not 0 <= humidity <= 100:
                return _result("yellow", "verify",
                               detail="humidity_percent must "
                                      "be 0..100")
        key = (day, label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two observations for one seed "
                                  "label on one date; owner "
                                  "confirms which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "seed_label": label.strip()[:80],
                     "container_label": container.strip()[:80],
                     "humidity_percent": humidity,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["seed_label"]))
    humid = [r["seed_label"] for r in rows
             if threshold is not None
             and r["humidity_percent"] is not None
             and r["humidity_percent"] > threshold]
    if humid:
        level, decision = "yellow", "verify_humidity"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   humidity_alert_percent=threshold,
                   above_owner_humidity=humid,
                   note="log draft only; owner notes; no storage, "
                        "treatment or planting advice, "
                        "instruction or dosage; nothing moved, "
                        "treated, bought or sent",
                   plan_hash=_hash(rows))


def shop_window_display_checklist_draft_plan(
        items, owner_approved=False):
    """Shop window display checklist draft. Owner approves.

    Display price versus label price only: mismatches, missing
    labels and duplicates verify with the owner; expired items are
    red and never displayed or sold. Nothing is moved, printed,
    priced, sold or sent here.
    """
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list items for the window")
    rows, expired, mismatch, missing, duplicates = [], [], [], [], []
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        name = item.get("name")
        price = _num(item.get("price"))
        label_price = item.get("label_price")
        if label_price is not None:
            label_price = _num(label_price)
        qty = _num(item.get("qty", 1))
        if not isinstance(name, str) or not name.strip() or \
                price is None or price < 0 or qty is None or \
                qty < 0 or (item.get("label_price") is not None
                            and (label_price is None
                                 or label_price < 0)):
            return _result("yellow", "verify",
                           detail="name, price >= 0, qty >= 0 and "
                                  "valid label_price required")
        label = name.strip()[:80]
        if label.lower() in seen:
            duplicates.append(label)
        seen.add(label.lower())
        is_expired = item.get("expired") is True
        if is_expired:
            expired.append(label)
        if label_price is None:
            missing.append(label)
        elif label_price != price:
            mismatch.append(label)
        rows.append({"name": label, "price": price,
                     "label_price": label_price, "qty": qty,
                     "expired": is_expired})
    if expired:
        level, decision = "red", "expired_never_display"
    elif mismatch or missing or duplicates:
        level, decision = "yellow", "verify_window_labels"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, items=rows, expired=expired,
                   label_mismatch=mismatch, missing_label=missing,
                   duplicates=duplicates,
                   total_display_value=sum(
                       r["price"] * r["qty"] for r in rows),
                   checklist=["owner approves every item and "
                              "price before the window changes",
                              "label price matches shelf price; "
                              "expired items never displayed",
                              "window reachable to read from "
                              "outside, prices in large print",
                              "note the final window in writing "
                              "for the owner"],
                   note="checklist draft only; nothing moved, "
                        "printed, priced, sold or sent",
                   plan_hash=_hash(rows))


def accessible_library_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible library visit checklist. Consent first.

    Checklist only: no book is borrowed, reserved or renewed, no
    library card or document number is collected, nobody is
    tracked or located. Labels only; the person chooses the visit
    and confirms accessibility with the library's official
    channel. Reading choices stay with the person.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses day, time and who comes along",
             "confirm step-free entry, lift, accessible toilet "
             "and seating with the library's official channel",
             "ask about large-print, audio and screen-reader "
             "options the person wants",
             "quiet corner and rest breaks planned; card and "
             "documents stay with the person",
             "nothing is borrowed, reserved or renewed here; "
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; no book borrowed, reserved "
                        "or renewed; no card or document data; "
                        "nobody tracked or located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_water_point_checklist_plan(
        point_label, taps_total=None, taps_working=None,
        water_status="unknown", official_sources=None,
        features=None, immediate_danger=False):
    """Community water point checklist, official sources only.

    Opening, hours, rules and water safety come only from a named
    official source (official: ...). Water the official source
    calls unsafe is red and never distributed as drinking water;
    unknown safety verifies. Nobody is registered, tracked or
    located; no water is tested, treated or handed out here.
    """
    refused = _guard(point_label, water_status, official_sources,
                     features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    if water_status not in ("official_safe", "unknown",
                            "official_unsafe"):
        return _result("yellow", "verify",
                       detail="water_status must be official_safe, "
                              "unknown or official_unsafe")
    total = _num(taps_total)
    working = _num(taps_working)
    if total is None or working is None or total <= 0 or \
            working < 0 or working > total:
        return _result("yellow", "verify_taps",
                       detail="taps_total > 0 and working within "
                              "the total required")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours, rules and water safety only from "
             "the named official source",
             "unsafe or unknown water is never presented as "
             "drinking water",
             "step-free access, shade, seating and clear queue "
             "space; people bring their own containers",
             "nobody is registered by name; named volunteer "
             "reports faults through the official channel"]
    if water_status == "official_unsafe":
        level, decision = "red", "water_unsafe_never_distribute"
    elif not official:
        level, decision = "yellow", "verify_official_source"
    elif water_status == "unknown":
        level, decision = "yellow", "verify_water_safety"
    elif working == 0:
        level, decision = "yellow", "verify_no_working_taps"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   taps_total=total, taps_working=working,
                   water_status=water_status,
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "nobody registered, tracked or located; "
                        "no water tested, treated or handed "
                        "out here",
                   plan_hash=_hash([point_label, total, working,
                                    water_status, official,
                                    features]))


def tool_storage_observation_log_draft_plan(
        observations, owner_approved=False):
    """Tool storage observation log draft from owner notes.

    Records owner-entered observations only: no repair, sharpening
    or storage advice, no instruction. Damaged, needs-repair or
    unknown condition verifies with the owner; duplicate
    date/label verifies; nothing is moved, repaired, bought or
    sent.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date "
                              "and tool label")
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        label = obs.get("tool_label")
        storage = obs.get("storage_label", "")
        note = obs.get("note", "")
        condition = obs.get("condition", "unknown")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(storage, str) or \
                _CONTACT_RE.search(storage) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_tool_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in ("good", "needs_repair", "damaged",
                             "unknown"):
            return _result("yellow", "verify",
                           detail="condition must be good, "
                                  "needs_repair, damaged or "
                                  "unknown")
        key = (day, label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two observations for one tool "
                                  "label on one date; owner "
                                  "confirms which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "tool_label": label.strip()[:80],
                     "storage_label": storage.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["tool_label"]))
    attention = [r["tool_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_tool_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no repair, "
                        "sharpening or storage advice or "
                        "instruction; nothing moved, repaired, "
                        "bought or sent",
                   plan_hash=_hash(rows))


def cash_register_closing_checklist_draft_plan(
        expected_cash=None, counted_cash=None, card_total=0,
        other_total=0, tolerance=0, owner_approved=False):
    """Cash register closing checklist draft. Owner approves.

    Expected versus counted cash only: a difference beyond the
    owner's tolerance verifies with the owner, who decides every
    adjustment. No account, card or customer data; nothing is
    deposited, paid, adjusted or sent here.
    """
    values = {}
    for name, value in (("expected_cash", expected_cash),
                        ("counted_cash", counted_cash),
                        ("card_total", card_total),
                        ("other_total", other_total),
                        ("tolerance", tolerance)):
        num = _num(value)
        if num is None or num < 0:
            return _result("yellow", "verify",
                           detail=name + " must be a number >= 0")
        values[name] = num
    difference = values["counted_cash"] - values["expected_cash"]
    steps = ["count cash twice, with a second person when "
             "possible; note the counted total in writing",
             "compare card and other totals with the machine "
             "report; customer data never recorded here",
             "owner reviews any difference and decides every "
             "adjustment; nothing adjusted automatically",
             "owner decides deposit and next opening cash; "
             "nothing deposited or paid here"]
    if abs(difference) > values["tolerance"]:
        level, decision = "yellow", "verify_cash_difference"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision,
                   expected_cash=values["expected_cash"],
                   counted_cash=values["counted_cash"],
                   card_total=values["card_total"],
                   other_total=values["other_total"],
                   tolerance=values["tolerance"],
                   cash_difference=difference,
                   day_total=values["counted_cash"]
                   + values["card_total"] + values["other_total"],
                   checklist=steps,
                   note="checklist draft only; no account, card "
                        "or customer data; nothing deposited, "
                        "paid, adjusted or sent",
                   plan_hash=_hash(values))


def accessible_market_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible market visit checklist. Consent first.

    Checklist only: nothing is bought, paid or ordered, no card,
    PIN or document number is collected, nobody is tracked or
    located. Labels only; the person chooses the visit and
    confirms accessibility with the market's official channel.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses day, time, list and who comes along",
             "confirm step-free entry, wide aisles, accessible "
             "checkout and toilet with the market's official "
             "channel",
             "plan rest breaks and a quieter time when the "
             "person wants one",
             "card, PIN and documents stay with the person; "
             "the person pays, or asks for help, themselves",
             "nothing is bought, paid or ordered here; "
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing bought, paid or "
                        "ordered; no card, PIN or document data; "
                        "nobody tracked or located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_shade_rest_point_checklist_plan(
        point_label, seats_total=None, seats_available=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community shade and rest point checklist, official only.

    Opening, hours and rules come only from a named official
    source (official: ...). Nobody is registered, tracked or
    located; no medical advice or treatment is given here; a
    person who feels unwell is directed to a qualified
    professional or the local emergency service.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    total = _num(seats_total)
    available = _num(seats_available)
    if total is None or available is None or total <= 0 or \
            available < 0 or available > total:
        return _result("yellow", "verify_seats",
                       detail="seats_total > 0 and available "
                              "within the total required")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours and rules only from the named "
             "official source",
             "real shade, seating, step-free access and clear "
             "space to arrive and leave",
             "drinking water only when an official source "
             "confirms it; never promise water here",
             "nobody is registered by name; named volunteer "
             "reports faults through the official channel",
             "a person who feels unwell is directed to a "
             "qualified professional or emergency service; "
             "no medical advice or treatment here"]
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif available == 0:
        level, decision = "yellow", "verify_no_seats_available"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   seats_total=total, seats_available=available,
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "nobody registered, tracked or located; "
                        "no medical advice or treatment here",
                   plan_hash=_hash([point_label, total, available,
                                    official, features]))


def fence_gate_observation_log_draft_plan(
        observations, owner_approved=False):
    """Fence and gate observation log draft from owner notes.

    Records owner-entered observations only: no repair,
    construction or electrical advice or instruction. Damaged,
    needs-repair or unknown condition verifies with the owner;
    duplicate date/label verifies; nothing is moved, repaired,
    bought or sent.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date "
                              "and fence or gate label")
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        label = obs.get("fence_label")
        gate = obs.get("gate_label", "")
        note = obs.get("note", "")
        condition = obs.get("condition", "unknown")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(gate, str) or \
                _CONTACT_RE.search(gate) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_fence_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in ("good", "needs_repair", "damaged",
                             "unknown"):
            return _result("yellow", "verify",
                           detail="condition must be good, "
                                  "needs_repair, damaged or "
                                  "unknown")
        key = (day, label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two observations for one fence "
                                  "label on one date; owner "
                                  "confirms which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "fence_label": label.strip()[:80],
                     "gate_label": gate.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["fence_label"]))
    attention = [r["fence_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_fence_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no repair, "
                        "construction or electrical advice or "
                        "instruction; nothing moved, repaired, "
                        "bought or sent",
                   plan_hash=_hash(rows))


def shelf_restock_checklist_draft_plan(
        items, owner_approved=False):
    """Shelf restock checklist draft. Owner approves.

    Shelf quantity versus owner target only: the draft lists how
    much would bring each shelf to target; duplicates verify;
    expired items are red and never restocked or sold. Nothing
    is moved, ordered, paid or sent here.
    """
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list items for the shelf")
    rows, expired, duplicates = [], [], []
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        name = item.get("name")
        shelf = _num(item.get("shelf_qty"))
        target = _num(item.get("target_qty"))
        location = item.get("location_label", "")
        if not isinstance(name, str) or not name.strip() or \
                shelf is None or target is None or \
                shelf < 0 or target < 0:
            return _result("yellow", "verify",
                           detail="name, shelf_qty >= 0 and "
                                  "target_qty >= 0 required")
        if not isinstance(location, str) or \
                _CONTACT_RE.search(location):
            return _result("yellow", "verify_location_label",
                           detail="location is a short label only")
        label = name.strip()[:80]
        key = (label.lower(), location.strip().lower())
        if key in seen:
            duplicates.append(label)
        seen.add(key)
        is_expired = item.get("expired") is True
        if is_expired:
            expired.append(label)
        rows.append({"name": label, "shelf_qty": shelf,
                     "target_qty": target,
                     "restock_qty": max(target - shelf, 0),
                     "location_label": location.strip()[:80],
                     "expired": is_expired})
    if expired:
        level, decision = "red", "expired_never_restock"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_item"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, items=rows, expired=expired,
                   duplicates=duplicates,
                   to_restock=[r["name"] for r in rows
                               if r["restock_qty"] > 0],
                   total_restock_qty=sum(r["restock_qty"]
                                         for r in rows),
                   checklist=["count the shelf before restocking; "
                              "expired items never back on sale",
                              "oldest valid stock in front, new "
                              "stock behind, labels facing out",
                              "owner approves before anything is "
                              "moved, ordered or paid",
                              "note the final shelf in writing "
                              "for the owner"],
                   note="checklist draft only; nothing moved, "
                        "ordered, paid or sent",
                   plan_hash=_hash(rows))


def accessible_park_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible park visit checklist. Consent first.

    Checklist only: no ticket or activity is booked, no card,
    document or contact data is collected, nobody is tracked or
    located. Labels only; the person chooses the visit and
    confirms accessibility with the park's official channel.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses day, time, paths and who comes along",
             "confirm step-free paths, accessible toilet, shade "
             "and seating with the park's official channel",
             "plan rest breaks, water the person brings and a "
             "way to leave early when the person wants one",
             "documents and payment stay with the person; "
             "nothing is booked or paid here",
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing booked or paid; "
                        "no card, document or contact data; "
                        "nobody tracked or located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_first_aid_point_checklist_plan(
        point_label, staff_role="", supplies=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community first-aid point checklist, official only.

    Opening, hours, rules and who may help come only from a
    named official source (official: ...). This checklist never
    diagnoses, treats, prescribes or records a patient; care
    stays with qualified people on site. Nobody is registered,
    tracked or located.
    """
    refused = _guard(point_label, staff_role, supplies,
                     official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    if not isinstance(staff_role, str) or \
            _CONTACT_RE.search(staff_role):
        return _result("yellow", "verify_staff_role",
                       detail="staff_role is a role label only")
    supplies = supplies or []
    sources = official_sources or []
    features = features or []
    for value, name in ((supplies, "supplies"),
                        (sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    expired = [x.strip()[:80] for x in supplies
               if x.strip().lower().endswith(": expired")]
    steps = ["opening, hours, rules and who may help only from "
             "the named official source",
             "qualified people on site decide all care; this "
             "checklist never diagnoses, treats or prescribes",
             "expired supplies are never used; the named "
             "responsible person removes and replaces them",
             "nobody is registered by name here; no patient "
             "data is recorded, tracked or located",
             "immediate danger means calling the local "
             "emergency service now"]
    if expired:
        level, decision = "red", "expired_supplies_never_use"
    elif not official:
        level, decision = "yellow", "verify_official_source"
    elif not staff_role.strip():
        level, decision = "yellow", "verify_staff_role"
    elif not supplies or not features:
        level, decision = "yellow", "verify_supplies_and_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   staff_role=staff_role.strip()[:80],
                   supplies=[x.strip()[:80] for x in supplies
                             if x.strip()],
                   expired_supplies=expired,
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "no diagnosis, treatment or prescription "
                        "here; nobody registered, tracked or "
                        "located; no patient data",
                   plan_hash=_hash([point_label, staff_role,
                                    supplies, official, features]))


def irrigation_hose_observation_log_draft_plan(
        observations, owner_approved=False):
    """Irrigation hose observation log draft from owner notes.

    Records owner-entered observations only: no irrigation,
    repair or electrical advice or instruction, no dosage.
    Leaking, damaged or unknown condition verifies with the
    owner; duplicate date/label verifies; nothing is moved,
    repaired, bought or sent.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date "
                              "and hose label")
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        label = obs.get("hose_label")
        area = obs.get("area_label", "")
        note = obs.get("note", "")
        condition = obs.get("condition", "unknown")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(area, str) or \
                _CONTACT_RE.search(area) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_hose_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in ("good", "leaking", "damaged",
                             "unknown"):
            return _result("yellow", "verify",
                           detail="condition must be good, "
                                  "leaking, damaged or unknown")
        key = (day, label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two observations for one hose "
                                  "label on one date; owner "
                                  "confirms which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "hose_label": label.strip()[:80],
                     "area_label": area.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["hose_label"]))
    attention = [r["hose_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_hose_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no "
                        "irrigation, repair or electrical "
                        "advice or instruction; nothing moved, "
                        "repaired, bought or sent",
                   plan_hash=_hash(rows))


def customer_queue_checklist_draft_plan(
        tickets, service_points=None, owner_approved=False):
    """Customer queue checklist draft. Owner approves.

    Ticket labels only: no customer name, contact or document
    data. The draft keeps the owner's order, flags duplicates
    and a missing service point, and never decides priority,
    calls, messages or serves anyone here.
    """
    refused = _guard(tickets)
    if refused:
        return refused
    if not isinstance(tickets, (list, tuple)) or not tickets:
        return _result("yellow", "verify",
                       detail="list ticket labels in owner order")
    points = _num(service_points)
    if points is None or points < 0 or points != int(points):
        return _result("yellow", "verify_service_points",
                       detail="service_points must be a whole "
                              "number >= 0")
    rows, duplicates, seen = [], [], set()
    for ticket in tickets:
        if not isinstance(ticket, dict):
            return _result("yellow", "verify",
                           detail="each ticket is an object")
        label = ticket.get("ticket_label")
        need = ticket.get("need_label", "")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(need, str) or \
                _CONTACT_RE.search(need):
            return _result("yellow", "verify_ticket_label",
                           detail="ticket/need labels only; no "
                                  "customer contact or document "
                                  "data")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"position": len(rows) + 1,
                     "ticket_label": clean,
                     "need_label": need.strip()[:80]})
    if duplicates:
        level, decision = "yellow", "verify_duplicate_ticket"
    elif points == 0:
        level, decision = "yellow", "verify_no_service_point"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, tickets=rows,
                   duplicates=duplicates,
                   service_points=int(points),
                   waiting=len(rows),
                   checklist=["keep the owner's order; priority "
                              "rules are the owner's and the "
                              "law's, never decided here",
                              "call tickets by label only; no "
                              "customer data recorded here",
                              "owner approves before anyone is "
                              "called, messaged or served",
                              "note the final queue in writing "
                              "for the owner"],
                   note="checklist draft only; ticket labels "
                        "only; nobody called, messaged or "
                        "served here",
                   plan_hash=_hash([rows, int(points)]))


def accessible_museum_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible museum visit checklist. Consent first.

    Labels only; no ticket, tour or activity is booked or paid,
    no card/document/contact data is collected, nobody tracked.
    Accessibility is confirmed with the museum official channel.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses day, time, rooms and who comes along",
             "confirm step-free entry, lifts, accessible toilet, "
             "seating, large print/audio/tactile options with "
             "the museum's official channel",
             "plan quiet breaks, seating and a way to leave "
             "early when the person wants one",
             "documents and payment stay with the person; "
             "nothing is booked or paid here",
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing booked or paid; "
                        "no card, document or contact data; "
                        "nobody tracked or located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_shelter_point_checklist_plan(
        point_label, capacity=None, occupied=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community shelter point checklist, official sources only.

    Opening, hours, rules and eligibility only from a named
    official source. Nobody is registered, tracked or located;
    eligibility and admission are never decided here.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    cap, occ = _num(capacity), _num(occupied)
    if cap is None or occ is None or cap < 0 or occ < 0 or \
            cap != int(cap) or occ != int(occ):
        return _result("yellow", "verify_capacity",
                       detail="capacity and occupied must be "
                              "whole numbers >= 0")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours, rules and eligibility only from "
             "the named official source",
             "named responsible team decides admission and care; "
             "never decided here",
             "keep accessible entry, toilets, water and rest "
             "areas as the official source states",
             "nobody is registered by name here, tracked or "
             "located; no personal data recorded",
             "immediate danger means calling the local "
             "emergency service now"]
    if occ > cap:
        level, decision = "red", "over_capacity_never_admit_here"
    elif not official:
        level, decision = "yellow", "verify_official_source"
    elif cap == 0 or occ == cap:
        level, decision = "yellow", "verify_no_places"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   capacity=int(cap), occupied=int(occ),
                   places_free=max(0, int(cap - occ)),
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "eligibility/admission never decided "
                        "here; nobody registered, tracked or "
                        "located",
                   plan_hash=_hash([point_label, int(cap), int(occ),
                                    official, features]))


def soil_moisture_observation_log_draft_plan(
        observations, owner_approved=False,
        dry_alert_percent=None, wet_alert_percent=None):
    """Soil moisture observation log draft from owner notes.

    Owner readings only; no irrigation, planting, fertilizer
    or chemical advice, instruction or dosage. Readings outside
    owner-set alert limits verify; nothing moved/bought/sent.
    """
    refused = _guard(observations)
    if refused:
        return refused
    dry, wet = _num(dry_alert_percent), _num(wet_alert_percent)
    if (dry_alert_percent is not None and
            (dry is None or not 0 <= dry <= 100)) or \
            (wet_alert_percent is not None and
             (wet is None or not 0 <= wet <= 100)) or \
            (dry is not None and wet is not None and dry > wet):
        return _result("yellow", "verify_alert_limits",
                       detail="alert limits are owner percentages "
                              "0-100, dry <= wet")
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date, "
                              "plot label and moisture percent")
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        label = obs.get("plot_label")
        method = obs.get("method_label", "")
        note = obs.get("note", "")
        moisture = _num(obs.get("moisture_percent"))
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(method, str) or \
                _CONTACT_RE.search(method) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_plot_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if moisture is None or not 0 <= moisture <= 100:
            return _result("yellow", "verify_moisture",
                           detail="moisture_percent must be 0-100")
        key = (day, label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two readings for one plot "
                                  "label on one date; owner "
                                  "confirms which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "plot_label": label.strip()[:80],
                     "moisture_percent": moisture,
                     "method_label": method.strip()[:80],
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["plot_label"]))
    attention = [r["plot_label"] for r in rows
                 if (dry is not None and
                     r["moisture_percent"] < dry) or
                 (wet is not None and
                  r["moisture_percent"] > wet)]
    if attention:
        level, decision = "yellow", "verify_moisture_alert"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   dry_alert_percent=dry, wet_alert_percent=wet,
                   note="log draft only; owner readings; no "
                        "irrigation, planting, fertilizer or "
                        "chemical advice or dosage; nothing "
                        "moved, bought or sent",
                   plan_hash=_hash([rows, dry, wet]))


def opening_hours_sign_checklist_draft_plan(
        entries, owner_approved=False):
    """Opening-hours sign checklist draft. Owner approves.

    Draft only: nothing printed, posted, sent or changed.
    Times are owner-entered labels; duplicates and closing at
    or before opening verify with the owner.
    """
    refused = _guard(entries)
    if refused:
        return refused
    if not isinstance(entries, (list, tuple)) or not entries:
        return _result("yellow", "verify",
                       detail="list day entries for the sign")
    rows, duplicates, seen = [], [], set()
    time_re = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
    for entry in entries:
        if not isinstance(entry, dict):
            return _result("yellow", "verify",
                           detail="each entry is an object")
        day = entry.get("day_label")
        opens = entry.get("opens", "")
        closes = entry.get("closes", "")
        closed = entry.get("closed") is True
        note = entry.get("note_label", "")
        if not isinstance(day, str) or not day.strip() or \
                _CONTACT_RE.search(day) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_day_label",
                           detail="day/note labels only; no "
                                  "contact or personal data")
        if not closed and (not isinstance(opens, str) or
                           not isinstance(closes, str) or
                           not time_re.match(opens) or
                           not time_re.match(closes)):
            return _result("yellow", "verify_hours",
                           detail="opens/closes must be HH:MM, "
                                  "or closed=true")
        clean = day.strip()[:40]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"day_label": clean, "closed": closed,
                     "opens": "" if closed else opens,
                     "closes": "" if closed else closes,
                     "note_label": note.strip()[:80]})
    invalid = [r["day_label"] for r in rows if not r["closed"]
               and r["closes"] <= r["opens"]]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_day"
    elif invalid:
        level, decision = "yellow", "verify_closing_time"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, entries=rows,
                   duplicates=duplicates, invalid_days=invalid,
                   checklist=["owner confirms every day and hour "
                              "against the real schedule",
                              "large print, plain words, dates for "
                              "holiday changes named by owner",
                              "owner approves before anything is "
                              "printed, posted or sent",
                              "nothing is printed, posted, sent "
                              "or changed here"],
                   note="checklist draft only; owner approves "
                        "before printing/posting; nothing "
                        "printed, posted, sent or changed",
                   plan_hash=_hash(rows))


def accessible_beach_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible beach visit checklist. Consent first.

    Labels only; no chair, tour or activity is booked or paid,
    no card/document/contact data is collected, nobody tracked.
    Access and bathing safety are confirmed only with the
    beach's official channel/lifeguard service; no medical advice.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses day, time, place and who comes along",
             "confirm step-free access, beach wheelchair, accessible "
             "toilet/shower, shade and seating with the beach's "
             "official channel",
             "bathing only where and when the official lifeguard "
             "service says it is allowed; never decided here",
             "plan shade, water, rest breaks and a way to leave "
             "early when the person wants one",
             "documents and payment stay with the person; "
             "nothing is booked or paid here",
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing booked or paid; "
                        "no card, document or contact data; "
                        "bathing safety only from the official "
                        "lifeguard service; nobody tracked or "
                        "located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_sanitation_point_checklist_plan(
        point_label, toilets_total=None, toilets_working=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community sanitation point checklist, official sources only.

    Opening, hours, rules and hygiene guidance only from a named
    official source. Nobody is registered, tracked or located;
    cleaning/repair is never done or instructed here.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    total, working = _num(toilets_total), _num(toilets_working)
    if total is None or working is None or total < 0 or \
            working < 0 or total != int(total) or \
            working != int(working) or working > total:
        return _result("yellow", "verify_toilets",
                       detail="toilets_total/working must be whole "
                              "numbers >= 0, working <= total")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours, rules and hygiene guidance only "
             "from the named official source",
             "named responsible team decides cleaning, repair "
             "and supplies; never done or instructed here",
             "keep accessible toilet, handwashing, water and "
             "lighting as the official source states",
             "broken or closed facilities stay out of use until "
             "the responsible team clears them",
             "nobody is registered by name here, tracked or "
             "located; no personal data recorded",
             "immediate danger means calling the local "
             "emergency service now"]
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif total == 0 or working == 0:
        level, decision = "yellow", "verify_no_working_toilets"
    elif working < total:
        level, decision = "yellow", "verify_broken_toilets"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   toilets_total=int(total),
                   toilets_working=int(working),
                   toilets_out_of_use=int(total - working),
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "cleaning/repair never done or instructed "
                        "here; nobody registered, tracked or "
                        "located",
                   plan_hash=_hash([point_label, int(total),
                                    int(working), official,
                                    features]))


def crop_row_observation_log_draft_plan(
        observations, owner_approved=False):
    """Crop row observation log draft from owner notes.

    Owner notes only; no planting, irrigation, fertilizer,
    pesticide or harvest advice, instruction or dosage.
    Damaged/needs-attention/unknown rows verify with the owner.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date, "
                              "row label, crop label, condition")
    allowed = {"good", "needs_attention", "damaged", "unknown"}
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        row_label = obs.get("row_label")
        crop_label = obs.get("crop_label", "")
        condition = obs.get("condition", "unknown")
        note = obs.get("note", "")
        if not isinstance(row_label, str) or \
                not row_label.strip() or \
                _CONTACT_RE.search(row_label) or \
                not isinstance(crop_label, str) or \
                _CONTACT_RE.search(crop_label) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_row_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_attention, damaged or "
                                  "unknown")
        key = (day, row_label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two notes for one row label "
                                  "on one date; owner confirms "
                                  "which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "row_label": row_label.strip()[:80],
                     "crop_label": crop_label.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["row_label"]))
    attention = [r["row_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_rows_attention"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no planting, "
                        "irrigation, fertilizer, pesticide or "
                        "harvest advice or dosage; nothing "
                        "moved, bought or sent",
                   plan_hash=_hash(rows))


def storefront_cleaning_checklist_draft_plan(
        tasks, owner_approved=False):
    """Storefront cleaning checklist draft. Owner approves.

    Draft only: nothing cleaned, hired, bought, paid or sent.
    Height, roof and electrical work verify for a qualified
    professional; damaged/unknown areas verify with the owner.
    """
    refused = _guard(tasks)
    if refused:
        return refused
    if not isinstance(tasks, (list, tuple)) or not tasks:
        return _result("yellow", "verify",
                       detail="list cleaning task labels")
    allowed = {"good", "needs_cleaning", "damaged", "unknown"}
    risky = ("ladder", "roof", "electrical", "height",
             "escada", "telhado", "eletrica", "altura")
    rows, duplicates, seen = [], [], set()
    for task in tasks:
        if not isinstance(task, dict):
            return _result("yellow", "verify",
                           detail="each task is an object")
        area = task.get("area_label")
        condition = task.get("condition", "needs_cleaning")
        access = task.get("access_label", "")
        note = task.get("note_label", "")
        if not isinstance(area, str) or not area.strip() or \
                _CONTACT_RE.search(area) or \
                not isinstance(access, str) or \
                _CONTACT_RE.search(access) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_area_label",
                           detail="area/access/note labels only; "
                                  "no contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_cleaning, damaged or "
                                  "unknown")
        clean = area.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"area_label": clean, "condition": condition,
                     "access_label": access.strip()[:80],
                     "note_label": note.strip()[:80]})
    professional = [r["area_label"] for r in rows
                    if any(word in r["access_label"].lower()
                           for word in risky)]
    attention = [r["area_label"] for r in rows
                 if r["condition"] in ("damaged", "unknown")]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_area"
    elif professional:
        level, decision = "yellow", "verify_professional"
    elif attention:
        level, decision = "yellow", "verify_area_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, tasks=rows,
                   duplicates=duplicates,
                   needs_professional=professional,
                   needs_attention=attention,
                   checklist=["owner confirms every area and "
                              "condition against the real shop",
                              "height, roof and electrical work "
                              "only by a qualified professional",
                              "owner approves before anyone is "
                              "hired or anything is bought, "
                              "cleaned, paid or sent",
                              "nothing is cleaned, hired, bought, "
                              "paid or sent here"],
                   note="checklist draft only; owner approves "
                        "before hiring/cleaning; nothing "
                        "cleaned, hired, bought, paid or sent",
                   plan_hash=_hash(rows))


def accessible_theatre_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible theatre visit checklist. Consent first.

    Labels only; no ticket/seat is booked or paid, no card,
    document or contact data is collected, nobody tracked.
    Access features are confirmed only with the theatre's
    official channel; no medical advice.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses show, day, time, seats and who "
             "comes along",
             "confirm step-free entry, accessible seating and "
             "toilet, hearing loop, captions, audio description "
             "and large print with the theatre's official "
             "channel",
             "plan arrival, interval breaks, a quieter space "
             "when offered and a way to leave early when the "
             "person wants one",
             "tickets, documents and payment stay with the "
             "person; nothing is booked or paid here",
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing booked or paid; "
                        "no card, document or contact data; "
                        "access features only from the theatre's "
                        "official channel; nobody tracked or "
                        "located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_laundry_point_checklist_plan(
        point_label, machines_total=None, machines_working=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community laundry point checklist, official sources only.

    Opening, hours, rules and detergent/chemical guidance only
    from a named official source. Nobody is registered, tracked
    or located; repair, plumbing and electrical work are never
    done or instructed here.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    total, working = _num(machines_total), _num(machines_working)
    if total is None or working is None or total < 0 or \
            working < 0 or total != int(total) or \
            working != int(working) or working > total:
        return _result("yellow", "verify_machines",
                       detail="machines_total/working must be "
                              "whole numbers >= 0, working "
                              "<= total")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours, rules and detergent/chemical "
             "guidance only from the named official source",
             "named responsible team decides cleaning, repair, "
             "plumbing, electrical work and supplies; never "
             "done or instructed here",
             "keep step-free access, seating, water and "
             "lighting as the official source states",
             "broken machines stay out of use until the "
             "responsible team clears them",
             "nobody is registered by name here, tracked or "
             "located; no personal data recorded",
             "immediate danger means calling the local "
             "emergency service now"]
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif total == 0 or working == 0:
        level, decision = "yellow", "verify_no_working_machines"
    elif working < total:
        level, decision = "yellow", "verify_broken_machines"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   machines_total=int(total),
                   machines_working=int(working),
                   machines_out_of_use=int(total - working),
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "repair/plumbing/electrical work never "
                        "done or instructed here; nobody "
                        "registered, tracked or located",
                   plan_hash=_hash([point_label, int(total),
                                    int(working), official,
                                    features]))


def harvest_crate_observation_log_draft_plan(
        observations, owner_approved=False):
    """Harvest crate observation log draft from owner notes.

    Owner notes only; no harvest, storage, transport, sale or
    food-safety advice, instruction or dosage.
    Damaged/needs-attention/unknown crates verify with owner.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date, "
                              "crate label, crop label, condition")
    allowed = {"good", "needs_attention", "damaged", "unknown"}
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        crate_label = obs.get("crate_label")
        crop_label = obs.get("crop_label", "")
        condition = obs.get("condition", "unknown")
        note = obs.get("note", "")
        if not isinstance(crate_label, str) or \
                not crate_label.strip() or \
                _CONTACT_RE.search(crate_label) or \
                not isinstance(crop_label, str) or \
                _CONTACT_RE.search(crop_label) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_crate_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_attention, damaged or "
                                  "unknown")
        key = (day, crate_label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two notes for one crate label "
                                  "on one date; owner confirms "
                                  "which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "crate_label": crate_label.strip()[:80],
                     "crop_label": crop_label.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["crate_label"]))
    attention = [r["crate_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_crates_attention"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no harvest, "
                        "storage, transport, sale or food-safety "
                        "advice or dosage; nothing moved, "
                        "bought or sent",
                   plan_hash=_hash(rows))


def shop_entrance_mat_checklist_draft_plan(
        mats, owner_approved=False):
    """Shop entrance mat checklist draft. Owner approves.

    Draft only: nothing cleaned, replaced, bought, paid, moved
    or sent. Damaged/slippery/unknown mats verify with owner.
    """
    refused = _guard(mats)
    if refused:
        return refused
    if not isinstance(mats, (list, tuple)) or not mats:
        return _result("yellow", "verify",
                       detail="list entrance mat labels")
    allowed = {"good", "needs_cleaning", "damaged", "slippery",
               "unknown"}
    rows, duplicates, seen = [], [], set()
    for mat in mats:
        if not isinstance(mat, dict):
            return _result("yellow", "verify",
                           detail="each mat is an object")
        label = mat.get("mat_label")
        condition = mat.get("condition", "needs_cleaning")
        location = mat.get("location_label", "")
        note = mat.get("note_label", "")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(location, str) or \
                _CONTACT_RE.search(location) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_mat_label",
                           detail="mat/location/note labels only; "
                                  "no contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_cleaning, damaged, "
                                  "slippery or unknown")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"mat_label": clean, "condition": condition,
                     "location_label": location.strip()[:80],
                     "note_label": note.strip()[:80]})
    attention = [r["mat_label"] for r in rows
                 if r["condition"] in ("damaged", "slippery",
                                       "unknown")]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_mat"
    elif attention:
        level, decision = "yellow", "verify_mat_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, mats=rows,
                   duplicates=duplicates,
                   needs_attention=attention,
                   checklist=["owner confirms every mat, place "
                              "and condition against the real "
                              "entrance",
                              "keep the entrance step-free and "
                              "clear; damaged or slippery mats "
                              "verify with the owner first",
                              "owner approves before anything is "
                              "cleaned, replaced, bought, paid, "
                              "moved or sent",
                              "nothing is cleaned, replaced, "
                              "bought, paid, moved or sent here"],
                   note="checklist draft only; owner approves "
                        "before cleaning/replacing; nothing "
                        "cleaned, replaced, bought, paid, "
                        "moved or sent",
                   plan_hash=_hash(rows))



def accessible_cinema_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible cinema visit checklist. Consent first.

    Labels only; no ticket/seat is booked or paid, no card,
    document or contact data is collected, nobody tracked.
    Access features are confirmed only with the cinema's
    official channel; no medical advice.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses film, day, time, seats and who "
             "comes along",
             "confirm step-free entry, accessible seating and "
             "toilet, hearing loop, captions/subtitles, audio "
             "description, large print and relaxed screening "
             "when offered with the cinema's official channel",
             "plan arrival, breaks, a quieter space "
             "when offered and a way to leave early when the "
             "person wants one",
             "tickets, documents and payment stay with the "
             "person; nothing is booked or paid here",
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing booked or paid; "
                        "no card, document or contact data; "
                        "access features only from the cinema's "
                        "official channel; nobody tracked or "
                        "located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_shower_point_checklist_plan(
        point_label, showers_total=None, showers_working=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community shower point checklist, official sources only.

    Opening, hours, rules and water and hygiene guidance only
    from a named official source. Nobody is registered, tracked
    or located; repair, plumbing and electrical work are never
    done or instructed here.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    total, working = _num(showers_total), _num(showers_working)
    if total is None or working is None or total < 0 or \
            working < 0 or total != int(total) or \
            working != int(working) or working > total:
        return _result("yellow", "verify_showers",
                       detail="showers_total/working must be "
                              "whole numbers >= 0, working "
                              "<= total")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours, rules and water and hygiene "
             "guidance only from the named official source",
             "named responsible team decides cleaning, repair, "
             "plumbing, electrical work and supplies; never "
             "done or instructed here",
             "keep step-free access, seating, water and "
             "lighting as the official source states",
             "broken showers stay out of use until the "
             "responsible team clears them",
             "nobody is registered by name here, tracked or "
             "located; no personal data recorded",
             "immediate danger means calling the local "
             "emergency service now"]
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif total == 0 or working == 0:
        level, decision = "yellow", "verify_no_working_showers"
    elif working < total:
        level, decision = "yellow", "verify_broken_showers"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   showers_total=int(total),
                   showers_working=int(working),
                   showers_out_of_use=int(total - working),
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "repair/plumbing/electrical work never "
                        "done or instructed here; nobody "
                        "registered, tracked or located",
                   plan_hash=_hash([point_label, int(total),
                                    int(working), official,
                                    features]))


def storage_bin_observation_log_draft_plan(
        observations, owner_approved=False):
    """Storage bin observation log draft from owner notes.

    Owner notes only; no storage, food-safety, chemical,
    transport or sale advice, instruction or dosage.
    Damaged/needs-attention/unknown bins verify with owner.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date, "
                              "bin label, contents label, condition")
    allowed = {"good", "needs_attention", "damaged", "unknown"}
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        bin_label = obs.get("bin_label")
        contents_label = obs.get("contents_label", "")
        condition = obs.get("condition", "unknown")
        note = obs.get("note", "")
        if not isinstance(bin_label, str) or \
                not bin_label.strip() or \
                _CONTACT_RE.search(bin_label) or \
                not isinstance(contents_label, str) or \
                _CONTACT_RE.search(contents_label) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_bin_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_attention, damaged or "
                                  "unknown")
        key = (day, bin_label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two notes for one bin label "
                                  "on one date; owner confirms "
                                  "which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "bin_label": bin_label.strip()[:80],
                     "contents_label": contents_label.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["bin_label"]))
    attention = [r["bin_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_bins_attention"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no storage, "
                        "food-safety, chemical, transport or sale "
                        "advice or dosage; nothing moved, "
                        "bought or sent",
                   plan_hash=_hash(rows))


def shop_doorway_lighting_checklist_draft_plan(
        lights, owner_approved=False):
    """Shop doorway lighting checklist draft. Owner approves.

    Draft only: nothing cleaned, repaired, replaced, bought, paid, moved
    or sent; electrical work is never done or instructed here.
    Damaged/flickering/unknown lights verify with owner and a
    qualified professional.
    """
    refused = _guard(lights)
    if refused:
        return refused
    if not isinstance(lights, (list, tuple)) or not lights:
        return _result("yellow", "verify",
                       detail="list doorway light labels")
    allowed = {"good", "needs_cleaning", "damaged",
               "flickering", "unknown"}
    rows, duplicates, seen = [], [], set()
    for light in lights:
        if not isinstance(light, dict):
            return _result("yellow", "verify",
                           detail="each light is an object")
        label = light.get("light_label")
        condition = light.get("condition", "needs_cleaning")
        location = light.get("location_label", "")
        note = light.get("note_label", "")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(location, str) or \
                _CONTACT_RE.search(location) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_light_label",
                           detail="light/location/note labels only; "
                                  "no contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_cleaning, damaged, "
                                  "flickering or unknown")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"light_label": clean, "condition": condition,
                     "location_label": location.strip()[:80],
                     "note_label": note.strip()[:80]})
    attention = [r["light_label"] for r in rows
                 if r["condition"] in ("damaged", "flickering",
                                       "unknown")]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_light"
    elif attention:
        level, decision = "yellow", "verify_light_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, lights=rows,
                   duplicates=duplicates,
                   needs_attention=attention,
                   checklist=["owner confirms every light, place "
                              "and condition against the real "
                              "entrance",
                              "keep the entrance step-free and "
                              "clear; damaged or flickering lights "
                              "verify with the owner and a qualified "
                              "professional first; electrical work "
                              "is never done or instructed here",
                              "owner approves before anything is "
                              "cleaned, repaired, replaced, bought, "
                              "paid, moved or sent",
                              "nothing is cleaned, repaired, replaced, "
                              "bought, paid, moved or sent here"],
                   note="checklist draft only; owner approves "
                        "before cleaning/repairing/replacing; "
                        "electrical work never done or instructed "
                        "here; nothing cleaned, repaired, replaced, "
                        "bought, paid, "
                        "moved or sent",
                   plan_hash=_hash(rows))


def accessible_stadium_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible stadium visit checklist. Consent first.

    Labels only; no ticket/seat is booked or paid, no card,
    document or contact data is collected, nobody tracked.
    Access features are confirmed only with the stadium's
    official channel; crowd safety stays with venue staff.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses event, day, time, seats and who "
             "comes along",
             "confirm step-free entry and routes, accessible "
             "seating and toilet, hearing loop, captions, audio "
             "description, large print, quieter space and "
             "accessible parking or drop-off when offered with "
             "the stadium's official channel",
             "plan arrival, breaks and a way to leave early; "
             "crowd safety, security and evacuation stay with "
             "the venue's named staff and official instructions",
             "tickets, documents and payment stay with the "
             "person; nothing is booked or paid here",
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing booked or paid; "
                        "no card, document or contact data; "
                        "access features only from the stadium's "
                        "official channel; crowd safety stays "
                        "with venue staff; nobody tracked or "
                        "located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_handwashing_point_checklist_plan(
        point_label, taps_total=None, taps_working=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community handwashing point checklist, official sources.

    Opening, hours, rules and water and hygiene guidance only
    from a named official source. Nobody is registered, tracked
    or located; repair, plumbing and electrical work are never
    done or instructed here.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    total, working = _num(taps_total), _num(taps_working)
    if total is None or working is None or total < 0 or \
            working < 0 or total != int(total) or \
            working != int(working) or working > total:
        return _result("yellow", "verify_taps",
                       detail="taps_total/working must be "
                              "whole numbers >= 0, working "
                              "<= total")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours, rules and water and hygiene "
             "guidance only from the named official source",
             "named responsible team decides cleaning, repair, "
             "plumbing, electrical work, soap and supplies; "
             "never done or instructed here",
             "keep step-free access, reachable taps, seating, "
             "water and lighting as the official source states",
             "broken taps stay out of use until the "
             "responsible team clears them",
             "nobody is registered by name here, tracked or "
             "located; no personal data recorded",
             "immediate danger means calling the local "
             "emergency service now"]
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif total == 0 or working == 0:
        level, decision = "yellow", "verify_no_working_taps"
    elif working < total:
        level, decision = "yellow", "verify_broken_taps"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   taps_total=int(total),
                   taps_working=int(working),
                   taps_out_of_use=int(total - working),
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "repair/plumbing/electrical work never "
                        "done or instructed here; nobody "
                        "registered, tracked or located",
                   plan_hash=_hash([point_label, int(total),
                                    int(working), official,
                                    features]))


def watering_can_observation_log_draft_plan(
        observations, owner_approved=False):
    """Watering can observation log draft from owner notes.

    Owner notes only; no watering, irrigation, planting,
    fertilizer, chemical or harvest advice or dosage.
    Damaged/needs-attention/unknown cans verify with owner.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date, "
                              "can label, area label, condition")
    allowed = {"good", "needs_attention", "damaged", "unknown"}
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        can_label = obs.get("can_label")
        area_label = obs.get("area_label", "")
        condition = obs.get("condition", "unknown")
        note = obs.get("note", "")
        if not isinstance(can_label, str) or \
                not can_label.strip() or \
                _CONTACT_RE.search(can_label) or \
                not isinstance(area_label, str) or \
                _CONTACT_RE.search(area_label) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_can_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_attention, damaged or "
                                  "unknown")
        key = (day, can_label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two notes for one can label "
                                  "on one date; owner confirms "
                                  "which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "can_label": can_label.strip()[:80],
                     "area_label": area_label.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["can_label"]))
    attention = [r["can_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_cans_attention"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no watering, "
                        "irrigation, planting, fertilizer, "
                        "chemical or harvest advice or dosage; "
                        "nothing moved, bought or sent",
                   plan_hash=_hash(rows))


def shop_window_sign_checklist_draft_plan(
        signs, owner_approved=False):
    """Shop window sign checklist draft. Owner approves.

    Draft only: nothing printed, posted, cleaned, repaired,
    replaced, bought, paid, moved or sent here. Damaged, faded
    or unknown signs verify with the owner first.
    """
    refused = _guard(signs)
    if refused:
        return refused
    if not isinstance(signs, (list, tuple)) or not signs:
        return _result("yellow", "verify",
                       detail="list window sign labels")
    allowed = {"good", "needs_cleaning", "damaged",
               "faded", "unknown"}
    rows, duplicates, seen = [], [], set()
    for sign in signs:
        if not isinstance(sign, dict):
            return _result("yellow", "verify",
                           detail="each sign is an object")
        label = sign.get("sign_label")
        condition = sign.get("condition", "needs_cleaning")
        location = sign.get("location_label", "")
        note = sign.get("note_label", "")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(location, str) or \
                _CONTACT_RE.search(location) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_sign_label",
                           detail="sign/location/note labels only; "
                                  "no contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_cleaning, damaged, "
                                  "faded or unknown")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"sign_label": clean, "condition": condition,
                     "location_label": location.strip()[:80],
                     "note_label": note.strip()[:80]})
    attention = [r["sign_label"] for r in rows
                 if r["condition"] in ("damaged", "faded",
                                       "unknown")]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_sign"
    elif attention:
        level, decision = "yellow", "verify_sign_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, signs=rows,
                   duplicates=duplicates,
                   needs_attention=attention,
                   checklist=["owner confirms every sign, place, "
                              "wording and condition against the "
                              "real window",
                              "keep the entrance and window access "
                              "step-free and clear; damaged or "
                              "faded signs verify with the owner "
                              "first",
                              "owner approves before anything is "
                              "printed, posted, cleaned, repaired, "
                              "replaced, bought, paid, moved or sent",
                              "nothing is printed, posted, cleaned, "
                              "repaired, replaced, bought, paid, "
                              "moved or sent here"],
                   note="checklist draft only; owner approves "
                        "before printing/posting/cleaning/"
                        "repairing/replacing; nothing printed, "
                        "posted, cleaned, repaired, replaced, "
                        "bought, paid, moved or sent",
                   plan_hash=_hash(rows))


def accessible_concert_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible concert visit checklist. Consent first.

    Labels only; no ticket/seat is booked or paid, no card,
    document or contact data is collected, nobody tracked.
    Access features are confirmed only with the venue's
    official channel; crowd safety stays with venue staff.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses concert, day, time, seats and who "
             "comes along",
             "confirm step-free entry and routes, accessible "
             "seating and toilet, hearing loop, captions, audio "
             "description, large print, quieter space, ear "
             "protection and accessible parking or drop-off when "
             "offered with the venue's official channel",
             "plan arrival, breaks and a way to leave early; "
             "crowd safety, security, sound levels and "
             "evacuation stay with the venue's named staff and "
             "official instructions",
             "tickets, documents and payment stay with the "
             "person; nothing is booked or paid here",
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing booked or paid; "
                        "no card, document or contact data; "
                        "access features only from the venue's "
                        "official channel; crowd safety stays "
                        "with venue staff; nobody tracked or "
                        "located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_bicycle_repair_point_checklist_plan(
        point_label, stands_total=None, stands_working=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community bicycle repair point checklist, official sources.

    Opening, hours, rules and repair guidance only from a
    named official source. Nobody is registered, tracked or
    located; safety-critical checks stay with the named
    responsible team; no repair is done or instructed here.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    total, working = _num(stands_total), _num(stands_working)
    if total is None or working is None or total < 0 or \
            working < 0 or total != int(total) or \
            working != int(working) or working > total:
        return _result("yellow", "verify_stands",
                       detail="stands_total/working must be "
                              "whole numbers >= 0, working "
                              "<= total")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours, rules and repair guidance only "
             "from the named official source",
             "named responsible team decides tools, parts, "
             "repairs and safety-critical checks such as "
             "brakes and steering; never done or instructed "
             "here",
             "keep step-free access, clear work space, seating, "
             "water and lighting as the official source states",
             "broken stands or tools stay out of use until the "
             "responsible team clears them",
             "each owner decides about their own bicycle; "
             "nothing is repaired, bought, paid or sent here",
             "nobody is registered by name here, tracked or "
             "located; no personal data recorded",
             "immediate danger means calling the local "
             "emergency service now"]
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif total == 0 or working == 0:
        level, decision = "yellow", "verify_no_working_stands"
    elif working < total:
        level, decision = "yellow", "verify_broken_stands"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   stands_total=int(total),
                   stands_working=int(working),
                   stands_out_of_use=int(total - working),
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "safety-critical checks stay with the "
                        "responsible team; no repair done or "
                        "instructed here; nobody registered, "
                        "tracked or located",
                   plan_hash=_hash([point_label, int(total),
                                    int(working), official,
                                    features]))


def wheelbarrow_observation_log_draft_plan(
        observations, owner_approved=False):
    """Wheelbarrow observation log draft from owner notes.

    Owner notes only; no load, transport, planting,
    fertilizer, chemical or harvest advice or dosage.
    Damaged/needs-attention/unknown barrows verify with owner.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date, "
                              "barrow label, area label, condition")
    allowed = {"good", "needs_attention", "damaged", "unknown"}
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        barrow_label = obs.get("barrow_label")
        area_label = obs.get("area_label", "")
        condition = obs.get("condition", "unknown")
        note = obs.get("note", "")
        if not isinstance(barrow_label, str) or \
                not barrow_label.strip() or \
                _CONTACT_RE.search(barrow_label) or \
                not isinstance(area_label, str) or \
                _CONTACT_RE.search(area_label) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_barrow_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_attention, damaged or "
                                  "unknown")
        key = (day, barrow_label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two notes for one barrow label "
                                  "on one date; owner confirms "
                                  "which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "barrow_label": barrow_label.strip()[:80],
                     "area_label": area_label.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["barrow_label"]))
    attention = [r["barrow_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_barrows_attention"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no load, "
                        "transport, planting, fertilizer, "
                        "chemical or harvest advice or dosage; "
                        "nothing moved, bought or sent",
                   plan_hash=_hash(rows))


def shop_counter_bell_checklist_draft_plan(
        bells, owner_approved=False):
    """Shop counter bell checklist draft. Owner approves.

    Draft only: nothing cleaned, repaired, replaced, bought,
    paid, moved or sent here. Damaged, silent or unknown
    bells verify with the owner first.
    """
    refused = _guard(bells)
    if refused:
        return refused
    if not isinstance(bells, (list, tuple)) or not bells:
        return _result("yellow", "verify",
                       detail="list counter bell labels")
    allowed = {"good", "needs_cleaning", "damaged",
               "silent", "unknown"}
    rows, duplicates, seen = [], [], set()
    for bell in bells:
        if not isinstance(bell, dict):
            return _result("yellow", "verify",
                           detail="each bell is an object")
        label = bell.get("bell_label")
        condition = bell.get("condition", "needs_cleaning")
        location = bell.get("location_label", "")
        note = bell.get("note_label", "")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(location, str) or \
                _CONTACT_RE.search(location) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_bell_label",
                           detail="bell/location/note labels only; "
                                  "no contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_cleaning, damaged, "
                                  "silent or unknown")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"bell_label": clean, "condition": condition,
                     "location_label": location.strip()[:80],
                     "note_label": note.strip()[:80]})
    attention = [r["bell_label"] for r in rows
                 if r["condition"] in ("damaged", "silent",
                                       "unknown")]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_bell"
    elif attention:
        level, decision = "yellow", "verify_bell_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, bells=rows,
                   duplicates=duplicates,
                   needs_attention=attention,
                   checklist=["owner confirms every bell, place "
                              "and condition against the real "
                              "counter",
                              "keep the counter reachable and "
                              "clear; damaged or silent bells "
                              "verify with the owner first, and "
                              "another way to call for help "
                              "stays visible",
                              "owner approves before anything is "
                              "cleaned, repaired, replaced, "
                              "bought, paid, moved or sent",
                              "nothing is cleaned, repaired, "
                              "replaced, bought, paid, moved "
                              "or sent here"],
                   note="checklist draft only; owner approves "
                        "before cleaning/repairing/replacing; "
                        "nothing cleaned, repaired, replaced, "
                        "bought, paid, moved or sent",
                   plan_hash=_hash(rows))


def accessible_zoo_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible zoo visit checklist. Consent first.

    Labels only; no ticket is booked or paid, no card,
    document or contact data is collected, nobody tracked.
    Access features are confirmed only with the zoo's official
    channel; animal care, barriers and crowd safety stay with
    the zoo's named staff.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses zoo, day, time, route and who "
             "comes along",
             "confirm step-free entry and paths, accessible "
             "toilet, seating and shade, large print, audio "
             "description, tactile or quieter options, service "
             "animal rules and accessible parking or drop-off "
             "when offered with the zoo's official channel",
             "plan arrival, breaks, water and a way to leave "
             "early; animal care, feeding, barriers, crowd "
             "safety and evacuation stay with the zoo's named "
             "staff and official instructions; never feed, "
             "touch or approach an animal unless zoo staff "
             "explicitly allow it",
             "tickets, documents and payment stay with the "
             "person; nothing is booked or paid here",
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing booked or paid; "
                        "no card, document or contact data; "
                        "access features only from the zoo's "
                        "official channel; animal care and "
                        "barriers stay with zoo staff; nobody "
                        "tracked or located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_tool_lending_point_checklist_plan(
        point_label, tools_total=None, tools_available=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community tool lending point checklist, official sources.

    Opening, hours, lending rules and tool guidance only from
    a named official source. Nobody is registered, tracked or
    located; eligibility, deposits and lending decisions stay
    with the named responsible team; nothing is lent here.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    total, available = _num(tools_total), _num(tools_available)
    if total is None or available is None or total < 0 or \
            available < 0 or total != int(total) or \
            available != int(available) or available > total:
        return _result("yellow", "verify_tools",
                       detail="tools_total/available must be "
                              "whole numbers >= 0, available "
                              "<= total")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours, lending rules and tool guidance "
             "only from the named official source",
             "named responsible team decides eligibility, "
             "deposits, lending, returns and which tools may "
             "be lent; power tools and safety-critical tools "
             "only under the team's own rules and training; "
             "never lent, instructed or approved here",
             "keep step-free access, clear counter space, "
             "seating, water and lighting as the official "
             "source states",
             "damaged or unsafe tools stay out of lending until "
             "the responsible team clears them",
             "nothing is lent, reserved, bought, paid or sent "
             "here; no borrower name, document or contact is "
             "recorded here",
             "nobody is registered by name here, tracked or "
             "located; no personal data recorded",
             "immediate danger means calling the local "
             "emergency service now"]
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif total == 0 or available == 0:
        level, decision = "yellow", "verify_no_available_tools"
    elif available < total:
        level, decision = "yellow", "verify_unavailable_tools"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   tools_total=int(total),
                   tools_available=int(available),
                   tools_unavailable=int(total - available),
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "eligibility and lending decisions stay "
                        "with the responsible team; nothing "
                        "lent here; nobody registered, tracked "
                        "or located",
                   plan_hash=_hash([point_label, int(total),
                                    int(available), official,
                                    features]))


def hoe_observation_log_draft_plan(
        observations, owner_approved=False):
    """Hoe observation log draft from owner notes.

    Owner notes only; no planting, soil, fertilizer,
    chemical, sharpening, repair or harvest advice or dosage.
    Damaged/needs-attention/unknown hoes verify with owner.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date, "
                              "hoe label, area label, condition")
    allowed = {"good", "needs_attention", "damaged", "unknown"}
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        hoe_label = obs.get("hoe_label")
        area_label = obs.get("area_label", "")
        condition = obs.get("condition", "unknown")
        note = obs.get("note", "")
        if not isinstance(hoe_label, str) or \
                not hoe_label.strip() or \
                _CONTACT_RE.search(hoe_label) or \
                not isinstance(area_label, str) or \
                _CONTACT_RE.search(area_label) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_hoe_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_attention, damaged or "
                                  "unknown")
        key = (day, hoe_label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two notes for one hoe label "
                                  "on one date; owner confirms "
                                  "which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "hoe_label": hoe_label.strip()[:80],
                     "area_label": area_label.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["hoe_label"]))
    attention = [r["hoe_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_hoes_attention"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no "
                        "planting, soil, fertilizer, chemical, "
                        "sharpening, repair or harvest advice "
                        "or dosage; nothing moved, bought or "
                        "sent",
                   plan_hash=_hash(rows))


def shop_entrance_ramp_checklist_draft_plan(
        ramps, owner_approved=False):
    """Shop entrance ramp checklist draft. Owner approves.

    Draft only: nothing cleaned, repaired, built, replaced,
    bought, paid, moved or sent here. Damaged, loose,
    blocked or unknown ramps verify with the owner first;
    slope, structure and building rules stay with a qualified
    professional and the local official rules.
    """
    refused = _guard(ramps)
    if refused:
        return refused
    if not isinstance(ramps, (list, tuple)) or not ramps:
        return _result("yellow", "verify",
                       detail="list entrance ramp labels")
    allowed = {"good", "needs_cleaning", "damaged",
               "slippery", "blocked", "unknown"}
    rows, duplicates, seen = [], [], set()
    for ramp in ramps:
        if not isinstance(ramp, dict):
            return _result("yellow", "verify",
                           detail="each ramp is an object")
        label = ramp.get("ramp_label")
        condition = ramp.get("condition", "needs_cleaning")
        location = ramp.get("location_label", "")
        note = ramp.get("note_label", "")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(location, str) or \
                _CONTACT_RE.search(location) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_ramp_label",
                           detail="ramp/location/note labels "
                                  "only; no contact or "
                                  "personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_cleaning, damaged, "
                                  "slippery, blocked or unknown")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"ramp_label": clean, "condition": condition,
                     "location_label": location.strip()[:80],
                     "note_label": note.strip()[:80]})
    attention = [r["ramp_label"] for r in rows
                 if r["condition"] in ("damaged", "slippery",
                                       "blocked", "unknown")]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_ramp"
    elif attention:
        level, decision = "yellow", "verify_ramp_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, ramps=rows,
                   duplicates=duplicates,
                   needs_attention=attention,
                   checklist=["owner confirms every ramp, place "
                              "and condition against the real "
                              "entrance",
                              "keep the ramp and doorway clear, "
                              "step-free and well lit; damaged, "
                              "slippery, blocked or unknown "
                              "ramps verify with the owner "
                              "first, and another accessible "
                              "way in stays signposted when one "
                              "exists",
                              "slope, structure, handrails and "
                              "building or accessibility rules "
                              "stay with a qualified professional "
                              "and the local official rules; "
                              "never designed, built or "
                              "instructed here",
                              "owner approves before anything is "
                              "cleaned, repaired, built, "
                              "replaced, bought, paid, moved "
                              "or sent",
                              "nothing is cleaned, repaired, "
                              "built, replaced, bought, paid, "
                              "moved or sent here"],
                   note="checklist draft only; owner approves "
                        "before cleaning/repairing/building/"
                        "replacing; slope and structure stay "
                        "with a qualified professional; nothing "
                        "cleaned, repaired, built, replaced, "
                        "bought, paid, moved or sent",
                   plan_hash=_hash(rows))


def accessible_aquarium_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible aquarium visit checklist. Consent first.

    Labels only; no ticket is booked or paid, no card,
    document or contact data is collected, nobody tracked.
    Access features are confirmed only with the aquarium's official
    channel; animal care, barriers and crowd safety stay with
    the aquarium's named staff.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses aquarium, day, time, route and who "
             "comes along",
             "confirm step-free entry and viewing routes, accessible "
             "toilet, seating, large print, audio "
             "description, tactile or quieter options, low-light "
             "or flashing-light warnings, service animal rules "
             "and accessible parking or drop-off "
             "when offered with the aquarium's official channel",
             "plan arrival, breaks, water and a way to leave "
             "early; animal care, feeding, tank safety, glass "
             "barriers, crowd safety and evacuation stay with "
             "the aquarium's named staff and official "
             "instructions; never feed, touch or tap the glass "
             "or approach an animal unless aquarium staff "
             "explicitly allow it",
             "tickets, documents and payment stay with the "
             "person; nothing is booked or paid here",
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing booked or paid; "
                        "no card, document or contact data; "
                        "access features only from the aquarium's "
                        "official channel; animal care, tank "
                        "safety and barriers stay with aquarium "
                        "staff; nobody "
                        "tracked or located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_seed_library_point_checklist_plan(
        point_label, seeds_total=None, seeds_available=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community seed library point checklist, official sources.

    Opening, hours, borrowing rules and seed guidance only from
    a named official source. Nobody is registered, tracked or
    located; eligibility, deposits and lending decisions stay
    with the named responsible team; nothing is lent here.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    total, available = _num(seeds_total), _num(seeds_available)
    if total is None or available is None or total < 0 or \
            available < 0 or total != int(total) or \
            available != int(available) or available > total:
        return _result("yellow", "verify_seeds",
                       detail="seeds_total/available must be "
                              "whole numbers >= 0, available "
                              "<= total")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours, borrowing rules and seed guidance "
             "only from the named official source",
             "named responsible team decides eligibility, "
             "borrowing, returns and which seeds may be "
             "shared; seed identity, quality and local rules "
             "stay with the team and the official source; "
             "never shared, instructed or approved here, and "
             "no planting advice is given here",
             "keep step-free access, clear counter space, "
             "seating, water and lighting as the official "
             "source states",
             "mouldy, damaged, expired or unknown seeds stay "
             "out of sharing until the responsible team "
             "clears them; never share unknown seeds",
             "nothing is shared, reserved, bought, paid or sent "
             "here; no borrower name, document or contact is "
             "recorded here",
             "nobody is registered by name here, tracked or "
             "located; no personal data recorded",
             "immediate danger means calling the local "
             "emergency service now"]
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif total == 0 or available == 0:
        level, decision = "yellow", "verify_no_available_seeds"
    elif available < total:
        level, decision = "yellow", "verify_unavailable_seeds"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   seeds_total=int(total),
                   seeds_available=int(available),
                   seeds_unavailable=int(total - available),
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "eligibility and sharing decisions stay "
                        "with the responsible team; nothing "
                        "shared here; nobody registered, tracked "
                        "or located",
                   plan_hash=_hash([point_label, int(total),
                                    int(available), official,
                                    features]))


def rake_observation_log_draft_plan(
        observations, owner_approved=False):
    """Rake observation log draft from owner notes.

    Owner notes only; no planting, soil, fertilizer,
    chemical, sharpening, repair or harvest advice or dosage.
    Damaged/needs-attention/unknown rakes verify with owner.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date, "
                              "rake label, area label, condition")
    allowed = {"good", "needs_attention", "damaged", "unknown"}
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        rake_label = obs.get("rake_label")
        area_label = obs.get("area_label", "")
        condition = obs.get("condition", "unknown")
        note = obs.get("note", "")
        if not isinstance(rake_label, str) or \
                not rake_label.strip() or \
                _CONTACT_RE.search(rake_label) or \
                not isinstance(area_label, str) or \
                _CONTACT_RE.search(area_label) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_rake_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_attention, damaged or "
                                  "unknown")
        key = (day, rake_label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two notes for one rake label "
                                  "on one date; owner confirms "
                                  "which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "rake_label": rake_label.strip()[:80],
                     "area_label": area_label.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["rake_label"]))
    attention = [r["rake_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_rakes_attention"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no "
                        "planting, soil, fertilizer, chemical, "
                        "sharpening, repair or harvest advice "
                        "or dosage; nothing moved, bought or "
                        "sent",
                   plan_hash=_hash(rows))


def shop_entrance_handrail_checklist_draft_plan(
        handrails, owner_approved=False):
    """Shop entrance handrail checklist draft. Owner approves.

    Draft only: nothing cleaned, repaired, built, replaced,
    bought, paid, moved or sent here. Damaged, loose,
    blocked or unknown handrails verify with the owner first;
    fixing, strength, height, structure and
    building rules stay with a qualified
    professional and the local official rules.
    """
    refused = _guard(handrails)
    if refused:
        return refused
    if not isinstance(handrails, (list, tuple)) or not handrails:
        return _result("yellow", "verify",
                       detail="list entrance handrail labels")
    allowed = {"good", "needs_cleaning", "damaged",
               "loose", "blocked", "unknown"}
    rows, duplicates, seen = [], [], set()
    for handrail in handrails:
        if not isinstance(handrail, dict):
            return _result("yellow", "verify",
                           detail="each handrail is an object")
        label = handrail.get("handrail_label")
        condition = handrail.get("condition", "needs_cleaning")
        location = handrail.get("location_label", "")
        note = handrail.get("note_label", "")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(location, str) or \
                _CONTACT_RE.search(location) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_handrail_label",
                           detail="handrail/location/note labels "
                                  "only; no contact or "
                                  "personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_cleaning, damaged, "
                                  "loose, blocked or unknown")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"handrail_label": clean, "condition": condition,
                     "location_label": location.strip()[:80],
                     "note_label": note.strip()[:80]})
    attention = [r["handrail_label"] for r in rows
                 if r["condition"] in ("damaged", "loose",
                                       "blocked", "unknown")]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_handrail"
    elif attention:
        level, decision = "yellow", "verify_handrail_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, handrails=rows,
                   duplicates=duplicates,
                   needs_attention=attention,
                   checklist=["owner confirms every handrail, place "
                              "and condition against the real "
                              "entrance",
                              "keep the handrail and doorway clear, "
                              "step-free and well lit; damaged, "
                              "loose, blocked or unknown "
                              "handrails verify with the owner "
                              "first, and another accessible "
                              "way in stays signposted when one "
                              "exists",
                              "fixing, strength, height, structure and "
                              "building or accessibility rules "
                              "stay with a qualified professional "
                              "and the local official rules; "
                              "never designed, built or "
                              "instructed here",
                              "owner approves before anything is "
                              "cleaned, repaired, built, "
                              "replaced, bought, paid, moved "
                              "or sent",
                              "nothing is cleaned, repaired, "
                              "built, replaced, bought, paid, "
                              "moved or sent here"],
                   note="checklist draft only; owner approves "
                        "before cleaning/repairing/building/"
                        "replacing; fixing and structure stay "
                        "with a qualified professional; nothing "
                        "cleaned, repaired, built, replaced, "
                        "bought, paid, moved or sent",
                   plan_hash=_hash(rows))



def accessible_botanical_garden_visit_checklist_plan(
        visit_label, needs=None, supports=None, consent=False,
        helper_role="", sign_language=False):
    """Accessible botanical garden visit. Consent first.

    Labels only; no ticket booked or paid, no card, document
    or contact data, nobody tracked. Access features only from
    the garden's official channel; plant care, barriers,
    weather closures and evacuation stay with named staff.
    """
    refused = _guard(visit_label, needs, supports, helper_role)
    if refused:
        return refused
    if consent is not True:
        return _result("red", "needs_consent",
                       detail="explicit consent of the person is "
                              "required; nothing is recorded")
    if not isinstance(visit_label, str) or not visit_label.strip() \
            or _CONTACT_RE.search(visit_label):
        return _result("yellow", "verify_visit_label",
                       detail="use a short label only; no card, "
                              "document or contact data")
    needs = needs or []
    supports = supports or []
    for value, name in ((needs, "needs"), (supports, "supports")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) and v.strip() for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    if not isinstance(helper_role, str):
        return _result("yellow", "verify",
                       detail="helper_role is a role label")
    steps = ["person chooses garden, day, time, route and who "
             "comes along",
             "confirm step-free entry and paths, accessible "
             "toilet, seating and shade, large print, audio "
             "description, tactile or quieter options, "
             "scent/pollen or allergy warnings, service animal "
             "rules and accessible parking or drop-off when "
             "offered with the garden's official channel",
             "plan arrival, breaks, water, shade and a way to "
             "leave early; plant care, protected plants, "
             "barriers, ponds, weather closures, crowd safety "
             "and evacuation stay with the garden's named staff "
             "and official instructions; never pick, eat or "
             "touch a plant or cross a barrier unless garden "
             "staff explicitly allow it",
             "tickets, documents and payment stay with the "
             "person; nothing is booked or paid here",
             "nobody is tracked or located"]
    if sign_language is True:
        steps.append("book a qualified sign-language interpreter; "
                     "never invent signs")
    if not needs or not supports:
        level, decision = "yellow", "verify_needs_and_supports"
    elif not helper_role.strip():
        level, decision = "yellow", "verify_helper_role"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, visit=visit_label.strip()[:80],
                   needs=[n.strip()[:120] for n in needs],
                   supports=[x.strip()[:80] for x in supports],
                   helper_role=helper_role.strip()[:80],
                   checklist=steps,
                   interpreter_required=bool(sign_language is True),
                   note="checklist only; nothing booked or paid; "
                        "no card, document or contact data; "
                        "access features only from the garden's "
                        "official channel; plant care and "
                        "barriers stay with garden staff; nobody "
                        "tracked or located; labels only",
                   plan_hash=_hash([visit_label, needs, supports,
                                    helper_role, sign_language]))


def community_book_exchange_point_checklist_plan(
        point_label, books_total=None, books_available=None,
        official_sources=None, features=None,
        immediate_danger=False):
    """Community book exchange point, official sources only.

    Opening, hours and exchange rules only from a named
    official source. Nobody registered, tracked or located;
    eligibility and exchange decisions stay with the named
    responsible team; nothing is exchanged here.
    """
    refused = _guard(point_label, official_sources, features)
    if refused:
        return refused
    if immediate_danger is True:
        return _result("red", "call_emergency",
                       detail="immediate danger: call the local "
                              "emergency service now; this plan "
                              "never commands a rescue")
    if not isinstance(point_label, str) or not point_label.strip() \
            or _CONTACT_RE.search(point_label):
        return _result("yellow", "verify_point_label",
                       detail="use a short label only; no contact "
                              "or personal data")
    total, available = _num(books_total), _num(books_available)
    if total is None or available is None or total < 0 or \
            available < 0 or total != int(total) or \
            available != int(available) or available > total:
        return _result("yellow", "verify_books",
                       detail="books_total/available must be "
                              "whole numbers >= 0, available "
                              "<= total")
    sources = official_sources or []
    features = features or []
    for value, name in ((sources, "official_sources"),
                        (features, "features")):
        if not isinstance(value, (list, tuple)) or not all(
                isinstance(v, str) for v in value):
            return _result("yellow", "verify",
                           detail=name + " must be a list of texts")
    official = [x.strip()[:120] for x in sources
                if x.strip().lower().startswith("official:")]
    steps = ["opening, hours and exchange rules only from the "
             "named official source",
             "named responsible team decides eligibility, "
             "exchange, returns and which books may be shared; "
             "never decided, instructed or approved here",
             "keep step-free access, clear counter space, "
             "seating, water and lighting as the official "
             "source states",
             "mouldy, damaged, wet or unknown books stay out "
             "of exchange until the responsible team clears "
             "them; never share unknown books",
             "nothing is exchanged, reserved, bought, paid or "
             "sent here; no reader name, document or contact "
             "is recorded here",
             "nobody is registered by name here, tracked or "
             "located; no personal data recorded",
             "immediate danger means calling the local "
             "emergency service now"]
    if not official:
        level, decision = "yellow", "verify_official_source"
    elif total == 0 or available == 0:
        level, decision = "yellow", "verify_no_available_books"
    elif available < total:
        level, decision = "yellow", "verify_unavailable_books"
    elif not features:
        level, decision = "yellow", "verify_features"
    else:
        level, decision = "green", "plan_ready"
    return _result(level, decision, point=point_label.strip()[:80],
                   books_total=int(total),
                   books_available=int(available),
                   books_unavailable=int(total - available),
                   official_sources=official,
                   features=[f.strip()[:80] for f in features
                             if f.strip()],
                   checklist=steps,
                   note="checklist only; official sources only; "
                        "eligibility and exchange decisions stay "
                        "with the responsible team; nothing "
                        "exchanged here; nobody registered, "
                        "tracked or located",
                   plan_hash=_hash([point_label, int(total),
                                    int(available), official,
                                    features]))


def shovel_observation_log_draft_plan(
        observations, owner_approved=False):
    """Shovel observation log draft from owner notes.

    Owner notes only; no digging, planting, soil, fertilizer,
    chemical, sharpening, repair or harvest advice or dosage.
    Damaged/needs-attention/unknown shovels verify with owner.
    """
    refused = _guard(observations)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list owner observations with date, "
                              "shovel label, area label, condition")
    allowed = {"good", "needs_attention", "damaged", "unknown"}
    rows, seen = [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        try:
            day = date.fromisoformat(obs.get("date"))
        except (TypeError, ValueError):
            return _result("yellow", "verify",
                           detail="date must be YYYY-MM-DD")
        shovel_label = obs.get("shovel_label")
        area_label = obs.get("area_label", "")
        condition = obs.get("condition", "unknown")
        note = obs.get("note", "")
        if not isinstance(shovel_label, str) or \
                not shovel_label.strip() or \
                _CONTACT_RE.search(shovel_label) or \
                not isinstance(area_label, str) or \
                _CONTACT_RE.search(area_label) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_shovel_label",
                           detail="short labels/notes only; no "
                                  "contact or personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_attention, damaged or "
                                  "unknown")
        key = (day, shovel_label.strip().lower())
        if key in seen:
            return _result("yellow", "verify_duplicate_date",
                           detail="two notes for one shovel label "
                                  "on one date; owner confirms "
                                  "which one")
        seen.add(key)
        rows.append({"date": day.isoformat(),
                     "shovel_label": shovel_label.strip()[:80],
                     "area_label": area_label.strip()[:80],
                     "condition": condition,
                     "note": note.strip()[:160]})
    rows.sort(key=lambda r: (r["date"], r["shovel_label"]))
    attention = [r["shovel_label"] for r in rows
                 if r["condition"] != "good"]
    if attention:
        level, decision = "yellow", "verify_shovels_attention"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(level, decision, observations=rows,
                   latest=rows[-1], count=len(rows),
                   needs_attention=attention,
                   note="log draft only; owner notes; no digging, "
                        "planting, soil, fertilizer, chemical, "
                        "sharpening, repair or harvest advice "
                        "or dosage; nothing moved, bought or "
                        "sent",
                   plan_hash=_hash(rows))


def shop_entrance_door_handle_checklist_draft_plan(
        handles, owner_approved=False):
    """Shop entrance door handle checklist draft.

    Draft only: nothing cleaned, repaired, replaced, bought,
    paid, moved or sent here. Damaged, loose, stuck, blocked
    or unknown handles verify with the owner first; locks,
    security and building rules stay with a qualified
    professional and the local official rules. Never
    instructs bypassing a lock or security device.
    """
    refused = _guard(handles)
    if refused:
        return refused
    if not isinstance(handles, (list, tuple)) or not handles:
        return _result("yellow", "verify",
                       detail="list entrance door handle labels")
    allowed = {"good", "needs_cleaning", "damaged", "loose",
               "stuck", "blocked", "unknown"}
    rows, duplicates, seen = [], [], set()
    for handle in handles:
        if not isinstance(handle, dict):
            return _result("yellow", "verify",
                           detail="each handle is an object")
        label = handle.get("handle_label")
        condition = handle.get("condition", "needs_cleaning")
        location = handle.get("location_label", "")
        note = handle.get("note_label", "")
        if not isinstance(label, str) or not label.strip() or \
                _CONTACT_RE.search(label) or \
                not isinstance(location, str) or \
                _CONTACT_RE.search(location) or \
                not isinstance(note, str) or \
                _CONTACT_RE.search(note):
            return _result("yellow", "verify_handle_label",
                           detail="handle/location/note labels "
                                  "only; no contact or "
                                  "personal data")
        if condition not in allowed:
            return _result("yellow", "verify_condition",
                           detail="condition must be good, "
                                  "needs_cleaning, damaged, "
                                  "loose, stuck, blocked or "
                                  "unknown")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"handle_label": clean, "condition": condition,
                     "location_label": location.strip()[:80],
                     "note_label": note.strip()[:80]})
    attention = [r["handle_label"] for r in rows
                 if r["condition"] in ("damaged", "loose",
                                       "stuck", "blocked",
                                       "unknown")]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_handle"
    elif attention:
        level, decision = "yellow", "verify_handle_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(level, decision, handles=rows,
                   duplicates=duplicates,
                   needs_attention=attention,
                   checklist=["owner confirms every handle, place "
                              "and condition against the real "
                              "entrance",
                              "keep the handle and doorway clear, "
                              "step-free and well lit; damaged, "
                              "loose, stuck, blocked or unknown "
                              "handles verify with the owner "
                              "first, and another accessible "
                              "way in stays signposted when one "
                              "exists",
                              "locks, security, fire-exit rules and "
                              "building or accessibility rules "
                              "stay with a qualified professional "
                              "and the local official rules; "
                              "never bypass a lock or security "
                              "device, and never designed, "
                              "repaired or instructed here",
                              "owner approves before anything is "
                              "cleaned, repaired, replaced, "
                              "bought, paid, moved or sent",
                              "nothing is cleaned, repaired, "
                              "replaced, bought, paid, moved "
                              "or sent here"],
                   note="checklist draft only; owner approves "
                        "before cleaning/repairing/replacing; "
                        "locks and security stay with a "
                        "qualified professional; nothing "
                        "cleaned, repaired, replaced, bought, "
                        "paid, moved or sent",
                   plan_hash=_hash(rows))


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
    checks.append(communication_card_plan(
        "es", consent=True)["level"] == "green")
    checks.append(family_meeting_blackout_plan(
        ["praca", "mercado do bairro"], ["mae", "vizinho"],
        ["docs-casa"])["level"] == "green")
    checks.append(harvest_fair_calendar_plan(
        [{"date": "2027-01-10", "crop": "milho", "kind": "fair"}],
        owner_approved=True)["level"] == "green")
    checks.append(small_shop_weekly_close_plan(
        [{"day": "seg", "sales": 100, "cash": 100}],
        [{"name": "arroz", "qty": 1, "target": 5}],
        owner_approved=True)["level"] == "green")
    checks.append(accessibility_service_desk_checklist_plan(
        "balcao da loja", ["letra grande"], consent=True,
        staff_role="atendente")["level"] == "green")
    checks.append(seasonal_hazard_review_plan(
        "rainy", ["alagamento"],
        official_sources=["official: defesa civil"])["level"]
        == "green")
    checks.append(seed_tool_inventory_draft_plan(
        [{"name": "milho", "kind": "seed", "qty": 3},
         {"name": "enxada", "kind": "tool", "qty": 1}],
        owner_approved=True)["level"] == "green")
    checks.append(supplier_quote_comparison_draft_plan(
        [{"supplier": "loja a", "item": "arroz",
          "unit_price": 10, "qty": 2},
         {"supplier": "loja b", "item": "arroz",
          "unit_price": 12, "qty": 2}],
        owner_approved=True)["cheapest_total"] == 20)
    checks.append(accessible_document_checklist_plan(
        "carta do banco", ["letra grande"], consent=True,
        formats=["papel grande"])["level"] == "green")
    checks.append(neighbour_checkin_plan(
        [{"label": "vizinha do 12", "role": "check-in"}],
        consent_all=True,
        official_alert_source="official: defesa civil")
        ["level"] == "green")
    checks.append(tool_maintenance_reminder_draft_plan(
        [{"name": "enxada", "next_due": "2027-02-01"}],
        today="2026-12-30", owner_approved=True)["level"]
        == "green")
    checks.append(price_label_shelf_checklist_draft_plan(
        [{"name": "arroz", "price": 10, "label_price": 9,
          "qty": 3}])["decision"] == "verify_label_mismatch")
    checks.append(accessible_form_support_checklist_plan(
        "formulario do banco", ["nome", "endereco"],
        ["letra grande"], consent=True,
        helper_role="atendente")["level"] == "green")
    checks.append(community_cooling_warming_point_checklist_plan(
        "salao da comunidade", "cooling",
        official_sources=["official: defesa civil"],
        features=["agua", "cadeiras"], capacity=50)["level"]
        == "green")
    checks.append(rainwater_tank_level_log_draft_plan(
        [{"date": "2026-12-28", "level_percent": 60},
         {"date": "2026-12-30", "level_liters": 700}],
        1000, owner_approved=True)["level"] == "green")
    checks.append(delivery_receiving_checklist_draft_plan(
        [{"name": "arroz", "expected_qty": 10,
          "received_qty": 9}])["decision"]
        == "verify_delivery_difference")
    checks.append(accessible_appointment_reminder_checklist_plan(
        "consulta de rotina", "2027-01-10", ["letra grande"],
        ["papel grande"], consent=True, helper_role="filha",
        today="2026-12-30")["level"] == "green")
    checks.append(community_supply_point_checklist_plan(
        "galpao da comunidade",
        [{"name": "agua", "qty": 20}],
        official_sources=["official: defesa civil"],
        features=["fila acessivel"])["level"] == "green")
    checks.append(compost_pile_observation_log_draft_plan(
        [{"date": "2026-12-30", "note": "umido",
          "temperature_c": 45}], owner_approved=True,
        temperature_alert_c=70)["level"] == "green")
    checks.append(returns_exchange_counter_checklist_draft_plan(
        [{"name": "camiseta", "qty": 1, "condition": "sealed",
          "requested_action": "exchange",
          "receipt_label": "nota-azul"}],
        owner_approved=True)["level"] == "green")
    checks.append(accessible_call_checklist_plan(
        "ligacao com a familia", "video", ["legendas"],
        ["camera fixa"], consent=True,
        helper_role="filha")["level"] == "green")
    checks.append(community_information_board_checklist_plan(
        "quadro da praca",
        [{"title": "ponto de agua aberto",
          "source": "official: defesa civil",
          "valid_until": "2027-01-10"}],
        official_sources=["official: defesa civil"],
        features=["letra grande"], today="2026-12-30")
        ["level"] == "green")
    checks.append(seed_germination_observation_log_draft_plan(
        [{"date": "2026-12-30", "seed_label": "milho",
          "sown": 20, "sprouted": 15}],
        owner_approved=True)["level"] == "green")
    checks.append(inventory_count_checklist_draft_plan(
        [{"name": "arroz", "expected_qty": 10, "counted_qty": 9}])
        ["decision"] == "verify_count_difference")
    checks.append(accessible_public_transport_trip_checklist_plan(
        "ida ao mercado", "bus", ["embarque sem degrau"],
        ["rampa"], consent=True, helper_role="filha")
        ["level"] == "green")
    checks.append(community_charging_point_checklist_plan(
        "salao da comunidade", 10, 9,
        official_sources=["official: defesa civil"],
        features=["cadeiras"])["level"] == "green")
    checks.append(seed_storage_observation_log_draft_plan(
        [{"date": "2026-12-30", "seed_label": "milho",
          "container_label": "pote 1", "humidity_percent": 40}],
        owner_approved=True, humidity_alert_percent=60)
        ["level"] == "green")
    checks.append(shop_window_display_checklist_draft_plan(
        [{"name": "arroz", "price": 10, "label_price": 9}])
        ["decision"] == "verify_window_labels")
    checks.append(accessible_library_visit_checklist_plan(
        "visita de sabado", ["letra grande"], ["rampa"],
        consent=True, helper_role="filha")["level"] == "green")
    checks.append(community_water_point_checklist_plan(
        "ponto da praca", 4, 4, water_status="official_safe",
        official_sources=["official: defesa civil"],
        features=["sombra"])["level"] == "green")
    checks.append(tool_storage_observation_log_draft_plan(
        [{"date": "2026-12-30", "tool_label": "enxada",
          "storage_label": "galpao", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(cash_register_closing_checklist_draft_plan(
        expected_cash=200, counted_cash=190)
        ["decision"] == "verify_cash_difference")
    checks.append(accessible_market_visit_checklist_plan(
        "mercado de sabado", ["corredor largo"], ["rampa"],
        consent=True, helper_role="filha")["level"] == "green")
    checks.append(community_shade_rest_point_checklist_plan(
        "sombra da praca", 20, 15,
        official_sources=["official: defesa civil"],
        features=["bancos"])["level"] == "green")
    checks.append(fence_gate_observation_log_draft_plan(
        [{"date": "2026-12-31", "fence_label": "cerca do fundo",
          "gate_label": "portao 1", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(shelf_restock_checklist_draft_plan(
        [{"name": "arroz", "shelf_qty": 2, "target_qty": 10,
          "location_label": "prateleira 1"}],
        owner_approved=True)["total_restock_qty"] == 8)
    checks.append(accessible_park_visit_checklist_plan(
        "parque de sabado", ["caminho sem degrau"], ["rampa"],
        consent=True, helper_role="filha")["level"] == "green")
    checks.append(community_first_aid_point_checklist_plan(
        "posto da praca", staff_role="equipe qualificada",
        supplies=["curativos"], features=["sombra"],
        official_sources=["official: defesa civil"])["level"]
        == "green")
    checks.append(irrigation_hose_observation_log_draft_plan(
        [{"date": "2026-12-31", "hose_label": "mangueira 1",
          "area_label": "horta", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(customer_queue_checklist_draft_plan(
        [{"ticket_label": "senha 1", "need_label": "balcao"}],
        service_points=2, owner_approved=True)["level"]
        == "green")
    checks.append(accessible_museum_visit_checklist_plan(
        "museu de sabado", ["letra grande"], ["rampa"],
        consent=True, helper_role="filha")["level"] == "green")
    checks.append(community_shelter_point_checklist_plan(
        "abrigo da escola", 50, 20,
        official_sources=["official: defesa civil"],
        features=["banheiro acessivel"])["level"] == "green")
    checks.append(soil_moisture_observation_log_draft_plan(
        [{"date": "2026-12-31", "plot_label": "canteiro 1",
          "moisture_percent": 45}], owner_approved=True,
        dry_alert_percent=25, wet_alert_percent=80)["level"]
        == "green")
    checks.append(opening_hours_sign_checklist_draft_plan(
        [{"day_label": "segunda", "opens": "08:00",
          "closes": "18:00"}], owner_approved=True)["level"]
        == "green")
    checks.append(accessible_beach_visit_checklist_plan(
        "praia de sabado", ["cadeira de praia acessivel"],
        ["rampa"], consent=True, helper_role="filha")["level"]
        == "green")
    checks.append(community_sanitation_point_checklist_plan(
        "banheiro da praca", 4, 4,
        official_sources=["official: defesa civil"],
        features=["lavatorio acessivel"])["level"] == "green")
    checks.append(crop_row_observation_log_draft_plan(
        [{"date": "2026-12-31", "row_label": "fileira 1",
          "crop_label": "milho", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(storefront_cleaning_checklist_draft_plan(
        [{"area_label": "vitrine", "condition": "needs_cleaning",
          "access_label": "chao"}], owner_approved=True)["level"]
        == "green")
    checks.append(accessible_theatre_visit_checklist_plan(
        "teatro de sabado", ["legenda"], ["rampa"],
        consent=True, helper_role="filha")["level"] == "green")
    checks.append(community_laundry_point_checklist_plan(
        "lavanderia da praca", 6, 6,
        official_sources=["official: defesa civil"],
        features=["bancos"])["level"] == "green")
    checks.append(harvest_crate_observation_log_draft_plan(
        [{"date": "2026-12-31", "crate_label": "caixa 1",
          "crop_label": "milho", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(shop_entrance_mat_checklist_draft_plan(
        [{"mat_label": "tapete da porta", "condition": "good",
          "location_label": "entrada"}],
        owner_approved=True)["level"] == "green")
    checks.append(accessible_cinema_visit_checklist_plan(
        "cinema de sabado", ["legenda"], ["rampa"],
        consent=True, helper_role="filha")["level"] == "green")
    checks.append(community_shower_point_checklist_plan(
        "chuveiro da praca", 6, 6,
        official_sources=["official: defesa civil"],
        features=["bancos"])["level"] == "green")
    checks.append(storage_bin_observation_log_draft_plan(
        [{"date": "2026-12-31", "bin_label": "recipiente 1",
          "contents_label": "milho", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(shop_doorway_lighting_checklist_draft_plan(
        [{"light_label": "luz da porta", "condition": "good",
          "location_label": "entrada"}],
        owner_approved=True)["level"] == "green")
    checks.append(accessible_stadium_visit_checklist_plan(
        "estadio de sabado", ["assento acessivel"], ["rampa"],
        consent=True, helper_role="filha")["level"] == "green")
    checks.append(community_handwashing_point_checklist_plan(
        "lavagem de maos da praca", 6, 6,
        official_sources=["official: defesa civil"],
        features=["sabao"])["level"] == "green")
    checks.append(watering_can_observation_log_draft_plan(
        [{"date": "2026-12-31", "can_label": "regador 1",
          "area_label": "horta", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(shop_window_sign_checklist_draft_plan(
        [{"sign_label": "placa da vitrine", "condition": "good",
          "location_label": "vitrine"}],
        owner_approved=True)["level"] == "green")
    checks.append(accessible_concert_visit_checklist_plan(
        "concerto de sabado", ["assento acessivel"], ["rampa"],
        consent=True, helper_role="filha")["level"] == "green")
    checks.append(community_bicycle_repair_point_checklist_plan(
        "reparo de bicicletas da praca", 4, 4,
        official_sources=["official: defesa civil"],
        features=["bancos"])["level"] == "green")
    checks.append(wheelbarrow_observation_log_draft_plan(
        [{"date": "2026-12-31", "barrow_label": "carrinho 1",
          "area_label": "horta", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(shop_counter_bell_checklist_draft_plan(
        [{"bell_label": "campainha do balcao", "condition": "good",
          "location_label": "balcao"}],
        owner_approved=True)["level"] == "green")
    checks.append(accessible_zoo_visit_checklist_plan(
        "zoologico de sabado", ["caminho sem degrau"], ["rampa"],
        consent=True, helper_role="filha")["level"] == "green")
    checks.append(community_tool_lending_point_checklist_plan(
        "emprestimo de ferramentas da praca", 20, 20,
        official_sources=["official: defesa civil"],
        features=["bancos"])["level"] == "green")
    checks.append(hoe_observation_log_draft_plan(
        [{"date": "2026-12-31", "hoe_label": "enxada 1",
          "area_label": "horta", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(shop_entrance_ramp_checklist_draft_plan(
        [{"ramp_label": "rampa da entrada", "condition": "good",
          "location_label": "entrada"}],
        owner_approved=True)["level"] == "green")
    checks.append(accessible_aquarium_visit_checklist_plan(
        "aquario de sabado", ["rota sem degrau"], ["rampa"],
        consent=True, helper_role="filha")["level"] == "green")
    checks.append(community_seed_library_point_checklist_plan(
        "biblioteca de sementes da praca", 30, 30,
        official_sources=["official: defesa civil"],
        features=["bancos"])["level"] == "green")
    checks.append(rake_observation_log_draft_plan(
        [{"date": "2026-12-31", "rake_label": "ancinho 1",
          "area_label": "horta", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(shop_entrance_handrail_checklist_draft_plan(
        [{"handrail_label": "corrimao da entrada",
          "condition": "good", "location_label": "entrada"}],
        owner_approved=True)["level"] == "green")
    checks.append(accessible_botanical_garden_visit_checklist_plan(
        "jardim botanico de sabado", ["caminho sem degrau"],
        ["rampa"], consent=True, helper_role="filha")["level"]
        == "green")
    checks.append(community_book_exchange_point_checklist_plan(
        "troca de livros da praca", 40, 40,
        official_sources=["official: defesa civil"],
        features=["bancos"])["level"] == "green")
    checks.append(shovel_observation_log_draft_plan(
        [{"date": "2026-12-31", "shovel_label": "pa 1",
          "area_label": "horta", "condition": "good"}],
        owner_approved=True)["level"] == "green")
    checks.append(shop_entrance_door_handle_checklist_draft_plan(
        [{"handle_label": "macaneta da porta",
          "condition": "good", "location_label": "entrada"}],
        owner_approved=True)["level"] == "green")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
