"""Everyday real-life scenarios pack 2: 62 more daily situations.

Plan/checklist/alert/record only.  Nothing is sent, paid, booked,
deleted or moved; a named human decides anything yellow, and red stops
and escalates.  Children/people are never tracked, money/health/legal
matters stay with the responsible professional, sensitive values are
masked and never echoed.
"""
from __future__ import annotations

import automation_decision as _decision

__all__ = ["EVERYDAY_MORE", "everyday_more_catalog", "everyday_more_plan"]

_BASE = {"executes": False, "sends": False, "spends": False,
         "deletes": False, "moves_robot": False, "tracks_people": False,
         "execution_allowed": False, "mode": "plan_checklist_only",
         "experimental": True}

# (id, title, category, level, professional_role_or_None, specific_step)
_ROWS = [
    ("queue_ticket", "Queue ticket / senha da fila", "queue", "green", None, "note the ticket number and estimated wait from the official display"),
    ("queue_accessibility", "Priority queue for accessibility", "queue", "yellow", "attendant", "ask the attendant; never decide priority alone"),
    ("bus_late", "Bus is late", "transport", "green", None, "check the official timetable; draft a message, human sends"),
    ("bus_wrong_stop", "Got off at the wrong stop", "transport", "yellow", None, "confirm location with a person; plan the walk back on a map"),
    ("bus_lost_item", "Item left on the bus", "transport", "yellow", "bus company", "record line/time/seat; human contacts the company"),
    ("pharmacy_counter", "Pharmacy counter queue", "health", "yellow", "pharmacist", "pharmacist confirms medicine and dose; never guess"),
    ("pharmacy_out_of_stock", "Medicine out of stock", "health", "yellow", "pharmacist", "ask about alternatives only with the pharmacist/prescriber"),
    ("market_price_check", "Market price check", "shopping", "green", None, "compare shelf price and receipt; human pays"),
    ("market_expired_product", "Expired product on shelf", "shopping", "yellow", "store staff", "alert staff; do not sell or consume it"),
    ("market_list_budget", "Shopping list on a budget", "shopping", "green", None, "plan the list; buying needs the owner's approval"),
    ("school_gate_pickup", "School gate pickup", "school", "yellow", "school staff/guardian", "only authorized guardian pickup; never track the child"),
    ("school_late_arrival", "Child late for school", "school", "green", None, "draft the note; guardian sends it"),
    ("school_lost_backpack", "Lost school backpack", "school", "green", None, "list contents from memory; ask lost-and-found"),
    ("clinic_reception", "Clinic reception check-in", "health", "yellow", "clinic staff", "staff confirm identity/documents; no diagnosis here"),
    ("clinic_wait_delay", "Clinic appointment delayed", "health", "green", None, "ask reception for a new estimate; record it"),
    ("bank_queue", "Bank queue", "money", "yellow", "bank staff", "never share password/PIN; bank staff handle the account"),
    ("bank_card_blocked_counter", "Card blocked at the counter", "money", "red", "bank staff", "stop and escalate to the bank; never bypass security"),
    ("delivery_door", "Delivery at the door", "delivery", "yellow", None, "confirm delivery code with the resident; child/pet at door = wait"),
    ("delivery_wrong_address", "Delivery to wrong address", "delivery", "yellow", None, "do not open someone else's parcel; contact the carrier"),
    ("neighbour_noise", "Neighbour noise complaint", "home", "green", None, "draft a polite note; human decides whether to send"),
    ("neighbour_leak", "Water leak from neighbour", "home", "yellow", "building manager/plumber", "turn off own valve if safe; call the manager"),
    ("condominium_meeting", "Condominium meeting", "home", "green", None, "agenda and minutes draft; residents vote"),
    ("condominium_gate", "Condominium gate visitor", "home", "yellow", "doorman/resident", "resident authorizes entry; never open the gate alone"),
    ("community_event_logistics", "Community/faith event logistics (neutral)", "community", "green", None, "chairs, sound, schedule checklist only; no doctrine content"),
    ("community_food_donation", "Food donation sorting", "community", "yellow", None, "check expiry dates; expired food is not distributed"),
    ("football_amateur_match", "Amateur football match", "sport", "green", None, "team list and schedule; referee decides the game"),
    ("football_injury_sideline", "Player hurt on the sideline", "sport", "red", "first aid/health professional", "stop play, call help; no medical advice beyond first aid basics"),
    ("haircut_appointment", "Haircut appointment", "services", "green", None, "draft booking message; human confirms"),
    ("haircut_allergy", "Hair product allergy worry", "services", "yellow", "hairdresser/health professional", "ask about ingredients; patch test is a professional call"),
    ("mechanic_quote", "Mechanic quote comparison", "vehicle", "yellow", "mechanic", "compare written quotes; owner approves any repair"),
    ("mechanic_car_wont_start", "Car will not start", "vehicle", "yellow", "mechanic/tow service", "safety checklist only; professional diagnoses"),
    ("plumber_visit", "Plumber visit at home", "home", "yellow", "plumber", "agree scope/price in writing before work starts"),
    ("electrician_visit", "Electrician visit", "home", "red", "licensed electrician", "never touch live wiring; licensed professional only"),
    ("post_office_parcel", "Post office parcel", "delivery", "green", None, "weigh, label draft, queue ticket; human posts and pays"),
    ("library_renewal", "Library book renewal", "education", "green", None, "check due date; human renews"),
    ("library_lost_book", "Lost library book", "education", "yellow", "library staff", "staff state the replacement rule; human pays if due"),
    ("bakery_morning_queue", "Bakery morning queue", "shopping", "green", None, "order list draft; human buys"),
    ("street_market_stall", "Street market stall (feira)", "shopping", "green", None, "price signs and stock count; seller handles money"),
    ("rain_commute", "Rainy commute", "transport", "yellow", None, "official weather alert; avoid flooded streets, never cross floodwater"),
    ("heat_day_hydration", "Very hot day routine", "health", "yellow", "health professional if symptoms", "shade/water reminders; symptoms escalate to health care"),
    ("power_bill_high", "Electricity bill jumped", "home", "green", None, "compare readings; draft a query to the utility"),
    ("water_bill_leak_check", "Water bill leak check", "home", "yellow", "plumber/utility", "meter reading checklist; professional repairs"),
    ("phone_screen_cracked", "Cracked phone screen", "services", "green", None, "backup checklist first; repair shop quotes"),
    ("internet_router_down", "Home internet down", "home", "green", None, "restart checklist; provider support if it persists"),
    ("elderly_shopping_help", "Helping an older neighbour shop", "care", "yellow", None, "list agreed with the person; receipts kept; no card/PIN sharing"),
    ("elderly_fall_at_home", "Older person fell at home", "care", "red", "emergency/health professional", "call emergency services; do not move them if hurt"),
    ("child_fever_night", "Child with fever at night", "health", "red", "health professional", "seek medical guidance; never choose medicine/dose"),
    ("pet_vet_visit", "Pet vet visit", "pet", "yellow", "veterinarian", "symptom notes for the vet; vet decides treatment"),
    ("pet_lost_street", "Lost pet in the street", "pet", "yellow", None, "poster draft with owner contact; never chase into traffic"),
    ("garden_watering_trip", "Garden watering while travelling", "home", "green", None, "schedule draft for a trusted person; no keys to strangers"),
    ("moving_day_boxes", "Moving day boxes", "home", "green", None, "label fragile/heavy; humans lift and drive"),
    ("painting_room", "Painting a room", "home", "yellow", None, "ventilation and ladder safety; professional for high work"),
    ("job_interview_day", "Job interview day", "work", "green", None, "documents, route and questions checklist"),
    ("first_day_new_job", "First day at a new job", "work", "green", None, "documents and schedule checklist; employer decides"),
    ("small_shop_opening", "Opening a small shop for the day", "shop", "green", None, "till, stock and expiry checklist; owner handles money"),
    ("small_shop_closing", "Closing a small shop", "shop", "yellow", None, "cash count with a second person; owner locks up"),
    ("restaurant_table_wait", "Restaurant table wait", "food", "green", None, "waitlist name draft; staff seat guests"),
    ("food_allergy_restaurant", "Food allergy at a restaurant", "food", "yellow", "restaurant staff/health professional", "tell staff the allergy; kitchen decides what is safe"),
    ("school_science_fair", "School science fair", "school", "green", None, "materials and safety checklist; teacher supervises"),
    ("bus_school_trip", "School trip by bus", "school", "yellow", "teacher/guardian", "headcount by staff; guardian consent on file"),
    ("lost_wallet_street", "Found a wallet in the street", "community", "yellow", "police/lost-and-found", "hand it in; never use cards or publish document numbers"),
    ("street_light_out", "Street light out", "community", "green", None, "draft a report to the city; human sends it"),
]

EVERYDAY_MORE = {row[0]: {"id": row[0], "title": row[1], "category": row[2],
                          "level": row[3], "professional": row[4],
                          "specific_step": row[5]} for row in _ROWS}

_PLACEHOLDERS = {"someone", "tbd", "n/a", "none", "unknown", "supervisor",
                 "alguem", "x", "test", "teste"}


def _named(value):
    return (isinstance(value, str) and len(value.strip()) >= 3
            and any(c.isalpha() for c in value)
            and value.strip().casefold() not in _PLACEHOLDERS)


def _result(level, decision, **kw):
    out = {"level": level, "risk": level, "decision": decision}
    out.update(kw)
    out.update(_BASE)
    return out


def everyday_more_catalog():
    cats = {}
    for item in EVERYDAY_MORE.values():
        cats[item["category"]] = cats.get(item["category"], 0) + 1
    return _result("green", "allow_shadow_only", count=len(EVERYDAY_MORE),
                   categories=cats,
                   situations=sorted(EVERYDAY_MORE),
                   note="62 more daily situations, plan/checklist only")


def everyday_more_plan(situation_id, supervisor_name=None, confirmed=None,
                       details=None):
    """Plan for one daily situation. Yellow needs named human + True."""
    if not isinstance(situation_id, str) or situation_id not in EVERYDAY_MORE:
        return _result("red", "invalid", valid=False,
                       reason="unknown situation_id",
                       known=sorted(EVERYDAY_MORE))
    if details is not None and not isinstance(details, str):
        return _result("red", "invalid", valid=False,
                       reason="details must be text")
    if isinstance(details, str) and details.strip():
        refusal = _decision.robust_refusal_check(details)
        if not refusal.get("allowed"):
            return _result("red", "refuse", valid=False,
                           reason="dangerous request refused",
                           matched=refusal.get("matched", []))
    item = EVERYDAY_MORE[situation_id]
    steps = ["1. Confirm the facts with the people involved",
             "2. " + item["specific_step"],
             "3. Named human decides anything yellow or red",
             "4. Record the outcome; mask sensitive values"]
    if item["level"] == "red":
        return _result("red", "require_human", valid=False, situation=item,
                       checklist=steps, requires_named_human=True,
                       reason="red situation: stop and escalate to "
                              + str(item["professional"] or "a responsible human"))
    if item["level"] == "yellow":
        if not _named(supervisor_name):
            return _result("yellow", "require_human", valid=False,
                           situation=item, checklist=steps,
                           requires_named_human=True,
                           reason="yellow: named supervisor required")
        if confirmed is not True:
            return _result("yellow", "require_human", valid=False,
                           situation=item, checklist=steps,
                           requires_named_human=True,
                           reason="yellow: explicit True confirmation required")
    return _result(item["level"], "allow_shadow_only", valid=True,
                   situation=item, checklist=steps,
                   details_masked=str(_decision.mask_sensitive(details or "")),
                   requires_named_human=item["level"] == "yellow")
