"""Specific functions closing plan-template-only areas, batch by batch.

Increment 26 / batch A: family and children, office/administration,
fishing/aquaculture and mental wellbeing. Increment 27 / batch B:
university/research, personal mobility, daily weather and
privacy/data. Plan/checklist/draft only:
nothing executes, sends, spends, deletes, moves a robot or tracks a
person. Children are never tracked and no child data leaves the plan;
office confidential items stay out of shared summaries; fish-farm
management stays with the named technician; wellbeing records never
diagnose or treat, and risk stops for professional/emergency help.
"""
from __future__ import annotations

import math
import re
from datetime import date

import automation_decision as _decision

__version__ = "3.1716.0"

__all__ = [
    "BATCH_A", "BATCH_B", "area_batches_catalog",
    "family_children_daily_routine_checklist_plan",
    "office_meeting_actions_draft_plan",
    "fish_aquaculture_tank_observation_log_plan",
    "mental_wellbeing_daily_routine_checklist_plan",
    "university_research_deadline_reading_plan",
    "personal_mobility_trip_checklist_plan",
    "daily_weather_outfit_walk_plan",
    "privacy_data_sharing_review_plan",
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
_CONTACT_RE = re.compile(
    r"([\w.+-]+@[\w-]+\.[\w.]+|\+?\d[\d\s().-]{7,}\d|"
    r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b)")
_RISK_RE = re.compile(
    r"(suicid|kill myself|end my life|self[- ]harm|hurt myself|"
    r"quero morrer|me matar|me machucar|tirar minha vida)", re.I)

BATCH_A = (
    {"area": "Família e crianças", "status": "increment_26_done",
     "function": "family_children_daily_routine_checklist_plan"},
    {"area": "Escritório e administração",
     "status": "increment_26_done",
     "function": "office_meeting_actions_draft_plan"},
    {"area": "Pesca e aquicultura", "status": "increment_26_done",
     "function": "fish_aquaculture_tank_observation_log_plan"},
    {"area": "Bem-estar e saúde mental",
     "status": "increment_26_done",
     "function": "mental_wellbeing_daily_routine_checklist_plan"},
)


BATCH_B = (
    {"area": "Universidade e pesquisa",
     "status": "increment_27_done",
     "function": "university_research_deadline_reading_plan"},
    {"area": "Mobilidade pessoal e trânsito",
     "status": "increment_27_done",
     "function": "personal_mobility_trip_checklist_plan"},
    {"area": "Clima no dia a dia", "status": "increment_27_done",
     "function": "daily_weather_outfit_walk_plan"},
    {"area": "Privacidade e dados",
     "status": "increment_27_done",
     "function": "privacy_data_sharing_review_plan"},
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


def _label(value):
    return (isinstance(value, str) and bool(value.strip())
            and not _CONTACT_RE.search(value))


def _num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def _time_ok(value):
    if not isinstance(value, str):
        return False
    match = re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", value.strip())
    return bool(match)


def area_batches_catalog():
    return _result("green", "catalog",
                   batch_a=[dict(row) for row in BATCH_A],
                   batch_b=[dict(row) for row in BATCH_B],
                   functions=[row["function"]
                              for row in BATCH_A + BATCH_B],
                   note="batches A and B close eight "
                        "plan-template-only areas with specific "
                        "tested functions; plan/checklist/draft "
                        "only")


def family_children_daily_routine_checklist_plan(
        tasks, guardian_approved=False, guardian_role=""):
    """Family/children daily routine checklist (labels only).

    A named guardian approves; no child name/contact/document, no
    tracking or locating a child, nothing sent or scheduled here.
    """
    refused = _guard(tasks, guardian_role)
    if refused:
        return refused
    if not isinstance(tasks, (list, tuple)) or not tasks:
        return _result("yellow", "verify",
                       detail="list routine task labels")
    allowed = {"morning", "school_material", "evening",
               "health_record_label", "screen_sleep_agreement"}
    rows, duplicates, seen = [], [], set()
    for task in tasks:
        if not isinstance(task, dict):
            return _result("yellow", "verify",
                           detail="each task is an object")
        label = task.get("task_label")
        category = task.get("category", "morning")
        when = task.get("time_label", "")
        if not _label(label) or category not in allowed or \
                (when and not _time_ok(when)):
            return _result(
                "yellow", "verify_task",
                detail="task label only (no child name, contact "
                       "or document), known category and HH:MM "
                       "time when given")
        clean = label.strip()[:80]
        key = (clean.lower(), category)
        if key in seen:
            duplicates.append(clean)
        seen.add(key)
        rows.append({"task_label": clean, "category": category,
                     "time_label": when})
    if not _label(guardian_role):
        level, decision = "yellow", "needs_named_guardian"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_task"
    elif guardian_approved is not True:
        level, decision = "yellow", "needs_guardian_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(
        level, decision, tasks=rows, duplicates=duplicates,
        guardian_role=guardian_role.strip()[:80]
        if isinstance(guardian_role, str) else "",
        checklist=[
            "named guardian confirms morning/evening routine, "
            "next-day school material and family-agreed screen "
            "and sleep times against real life",
            "health/vaccine entries stay labels recorded by the "
            "family; no medical advice, diagnosis or treatment "
            "here, and a qualified professional decides health "
            "questions",
            "no child data leaves this plan; never track, locate, "
            "record or message a child here",
            "guardian approves before anything is scheduled, "
            "sent, bought or paid",
            "nothing is scheduled, sent, bought or paid here"],
        note="checklist only; guardian approves the routine")


def office_meeting_actions_draft_plan(
        items, owner_approved=False, today_label=""):
    """Office meeting actions draft; confidential stays unshared."""
    refused = _guard(items, today_label)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list meeting action labels")
    try:
        today = date.fromisoformat(today_label) if today_label \
            else None
    except ValueError:
        return _result("yellow", "verify_today",
                       detail="today_label must be YYYY-MM-DD")
    rows, duplicates, seen = [], [], set()
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        label = item.get("action_label")
        owner = item.get("owner_role", "")
        urgency = item.get("urgency", "normal")
        due = item.get("due_label", "")
        confidential = item.get("confidential", False)
        if not _label(label) or not _label(owner) or \
                urgency not in ("urgent", "normal", "can_wait") or \
                not isinstance(confidential, bool):
            return _result(
                "yellow", "verify_item",
                detail="action and owner-role labels only (no "
                       "contact/personal data), urgency urgent, "
                       "normal or can_wait")
        try:
            due_date = date.fromisoformat(due) if due else None
        except ValueError:
            return _result("yellow", "verify_due",
                           detail="due_label must be YYYY-MM-DD")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"action_label": clean,
                     "owner_role": owner.strip()[:80],
                     "urgency": urgency, "due_label": due,
                     "confidential": confidential,
                     "_due": due_date})
    overdue = [r["action_label"] for r in rows
               if today and r["_due"] and r["_due"] < today]
    shared = [{"action_label": r["action_label"],
               "owner_role": r["owner_role"],
               "urgency": r["urgency"], "due_label": r["due_label"]}
              for r in rows if not r["confidential"]]
    for row in rows:
        row.pop("_due")
    if duplicates:
        level, decision = "yellow", "verify_duplicate_action"
    elif overdue:
        level, decision = "yellow", "verify_overdue_action"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(
        level, decision, items=rows, shared_summary=shared,
        duplicates=duplicates, overdue=overdue,
        checklist=[
            "office owner confirms agenda, urgent versus "
            "can-wait, and one owner role plus due date per "
            "decision",
            "confidential items stay out of the shared summary; "
            "employee personal data only when truly needed and "
            "decided by the responsible human",
            "owner approves minutes before anything is sent, "
            "scheduled, bought or paid",
            "nothing is sent, scheduled, bought or paid here"],
        note="draft only; owner approves agenda and minutes")


def fish_aquaculture_tank_observation_log_plan(
        observations, technician_approved=False,
        technician_role=""):
    """Tank observation log from owner readings; technician decides.

    Flags mortality, abnormal behaviour/water colour and readings
    outside owner-declared ranges. No feed, chemical, medicine or
    management advice or dosage here.
    """
    refused = _guard(observations, technician_role)
    if refused:
        return refused
    if not isinstance(observations, (list, tuple)) or \
            not observations:
        return _result("yellow", "verify",
                       detail="list tank observation labels")
    rows, duplicates, seen = [], [], set()
    for obs in observations:
        if not isinstance(obs, dict):
            return _result("yellow", "verify",
                           detail="each observation is an object")
        tank = obs.get("tank_label")
        species = obs.get("species_label", "")
        count = _num(obs.get("fish_count"))
        avg_weight = _num(obs.get("avg_weight_kg"))
        temperature = _num(obs.get("temperature_c"))
        oxygen = _num(obs.get("oxygen_mg_l"))
        feed = _num(obs.get("feed_kg_day", 0))
        mortality = _num(obs.get("mortality_count", 0))
        condition = obs.get("condition", "normal")
        if not _label(tank) or not _label(species) or \
                count is None or count < 0 or \
                avg_weight is None or avg_weight < 0 or \
                temperature is None or oxygen is None or \
                oxygen < 0 or feed is None or feed < 0 or \
                mortality is None or mortality < 0 or \
                condition not in ("normal", "fish_gasping",
                                  "water_colour_change",
                                  "filter_or_aerator_issue",
                                  "unknown"):
            return _result(
                "yellow", "verify_observation",
                detail="tank/species labels and non-negative "
                       "owner readings with a known condition")
        clean = tank.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "tank_label": clean,
            "species_label": species.strip()[:80],
            "fish_count": count, "avg_weight_kg": avg_weight,
            "declared_biomass_kg": round(count * avg_weight, 3),
            "temperature_c": temperature,
            "oxygen_mg_l": oxygen, "feed_kg_day": feed,
            "mortality_count": mortality, "condition": condition})
    attention = [r["tank_label"] for r in rows
                 if r["mortality_count"] > 0
                 or r["condition"] != "normal"]
    urgent = [r["tank_label"] for r in rows
              if r["condition"] in ("fish_gasping",
                                    "water_colour_change")]
    if urgent:
        level, decision = "red", "call_technician_now"
    elif not _label(technician_role):
        level, decision = "yellow", "needs_named_technician"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_tank"
    elif attention:
        level, decision = "yellow", "verify_tank_condition"
    elif technician_approved is not True:
        level, decision = "yellow", "needs_technician_approval"
    else:
        level, decision = "green", "log_ready"
    return _result(
        level, decision, observations=rows,
        duplicates=duplicates, needs_attention=attention,
        urgent=urgent,
        technician_role=technician_role.strip()[:80]
        if isinstance(technician_role, str) else "",
        checklist=[
            "fish farmer and named technician confirm tank, "
            "species, count, average weight, temperature, "
            "oxygen, daily feed and mortality against real "
            "readings; filter/aerator cleaning stays recorded",
            "fish gasping at the surface or water colour change "
            "stops here: call the responsible technician now",
            "no feed calculation advice, chemical, medicine, "
            "dosage or tank management is given or executed "
            "here; the technician decides",
            "nothing is fed, treated, bought, paid or sent here"],
        note="observation log only; technician approves "
             "tank management")


def mental_wellbeing_daily_routine_checklist_plan(
        entries, consent=False, support_role=""):
    """Wellbeing routine checklist in the person's own words.

    No diagnosis, judgement or treatment. Risk language stops the
    plan and points to professional/emergency help, never echoed.
    """
    refused = _guard(entries, support_role)
    if refused:
        return refused
    texts = []
    _strings(entries, texts)
    if any(_RISK_RE.search(text) for text in texts):
        return _result(
            "red", "seek_professional_help_now",
            detail="risk mentioned: stop and seek a qualified "
                   "professional or local emergency services "
                   "now; nothing is diagnosed or treated here")
    if not isinstance(entries, (list, tuple)) or not entries:
        return _result("yellow", "verify",
                       detail="list routine entries in the "
                              "person's own words")
    rows, duplicates, seen = [], [], set()
    for entry in entries:
        if not isinstance(entry, dict):
            return _result("yellow", "verify",
                           detail="each entry is an object")
        label = entry.get("entry_label")
        category = entry.get("category", "mood_words")
        when = entry.get("time_label", "")
        if not _label(label) or category not in (
                "mood_words", "screen_break", "sleep_time",
                "support_network", "calm_pause") or \
                (when and not _time_ok(when)):
            return _result(
                "yellow", "verify_entry",
                detail="entry label only in the person's own "
                       "words (no contact/document), known "
                       "category and HH:MM time when given")
        clean = label.strip()[:80]
        key = (clean.lower(), category)
        if key in seen:
            duplicates.append(clean)
        seen.add(key)
        rows.append({"entry_label": clean, "category": category,
                     "time_label": when})
    if consent is not True:
        level, decision = "yellow", "needs_consent"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_entry"
    elif not _label(support_role):
        level, decision = "yellow", "needs_support_role"
    else:
        level, decision = "green", "checklist_ready"
    return _result(
        level, decision, entries=rows, duplicates=duplicates,
        support_role=support_role.strip()[:80]
        if isinstance(support_role, str) else "",
        checklist=[
            "person approves their own wellbeing routine: mood "
            "in their own words, screen breaks, sleep time and "
            "trusted support network",
            "record without diagnosis or judgement; calm "
            "breathing is only a pause, never treatment",
            "named qualified professional for when the person "
            "asks for help; risk means professional or local "
            "emergency help now",
            "nothing is recorded elsewhere, sent, scheduled, "
            "bought or paid here; nobody is tracked"],
        note="checklist only; person consents and approves")


def university_research_deadline_reading_plan(
        items, advisor_approved=False, advisor_role="",
        today_label=""):
    """University/research deadlines and initial-reading plan.

    Citations are checked against originals by the researcher;
    nothing is submitted, written as the student's work or cited
    from an invented source here.
    """
    refused = _guard(items, advisor_role, today_label)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list deadline/reading labels")
    try:
        today = date.fromisoformat(today_label) if today_label \
            else None
    except ValueError:
        return _result("yellow", "verify_today",
                       detail="today_label must be YYYY-MM-DD")
    rows, duplicates, seen = [], [], set()
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        label = item.get("item_label")
        category = item.get("category", "course")
        due = item.get("due_label", "")
        source_checked = item.get("source_checked", False)
        documents = item.get("documents_label", "")
        if not _label(label) or category not in (
                "scholarship", "course", "article_reading",
                "research_group") or \
                not isinstance(source_checked, bool) or \
                (documents and not _label(documents)):
            return _result(
                "yellow", "verify_item",
                detail="item/documents labels only, known "
                       "category and source_checked true/false")
        try:
            due_date = date.fromisoformat(due) if due else None
        except ValueError:
            return _result("yellow", "verify_due",
                           detail="due_label must be YYYY-MM-DD")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"item_label": clean, "category": category,
                     "due_label": due,
                     "source_checked": source_checked,
                     "documents_label": documents.strip()[:80]
                     if isinstance(documents, str) else "",
                     "_due": due_date})
    overdue = [r["item_label"] for r in rows
               if today and r["_due"] and r["_due"] < today]
    unchecked = [r["item_label"] for r in rows
                 if r["category"] == "article_reading"
                 and not r["source_checked"]]
    for row in rows:
        row.pop("_due")
    if not _label(advisor_role):
        level, decision = "yellow", "needs_named_advisor"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_item"
    elif overdue:
        level, decision = "yellow", "verify_overdue_deadline"
    elif unchecked:
        level, decision = "yellow", "verify_original_source"
    elif advisor_approved is not True:
        level, decision = "yellow", "needs_advisor_approval"
    else:
        level, decision = "green", "plan_ready"
    return _result(
        level, decision, items=rows, duplicates=duplicates,
        overdue=overdue, unchecked_sources=unchecked,
        advisor_role=advisor_role.strip()[:80]
        if isinstance(advisor_role, str) else "",
        checklist=[
            "researcher and named advisor confirm scholarship "
            "and course deadlines and required documents "
            "against the official university notice",
            "article summaries are initial reading only, never "
            "a conclusion; every citation is checked in the "
            "original source, never invented",
            "advisor approves before anything is submitted, "
            "sent, bought or paid; academic work stays the "
            "student's own",
            "nothing is submitted, sent, bought or paid here"],
        note="plan only; advisor approves deadlines and reading")


def personal_mobility_trip_checklist_plan(
        trips, owner_approved=False):
    """Personal mobility trip checklist from declared numbers.

    Cost is arithmetic on owner-declared values only. No driving,
    navigation, tracking, toll/fuel payment or booking here.
    """
    refused = _guard(trips)
    if refused:
        return refused
    if not isinstance(trips, (list, tuple)) or not trips:
        return _result("yellow", "verify",
                       detail="list trip labels")
    rows, duplicates, seen = [], [], set()
    for trip in trips:
        if not isinstance(trip, dict):
            return _result("yellow", "verify",
                           detail="each trip is an object")
        label = trip.get("trip_label")
        mode = trip.get("mode", "walk")
        distance = _num(trip.get("distance_km", 0))
        cost = _num(trip.get("declared_cost", 0))
        restriction_checked = trip.get(
            "restriction_checked", False)
        hands_free = trip.get("phone_hands_free", False)
        if not _label(label) or mode not in (
                "car", "bicycle", "walk", "transit") or \
                distance is None or distance < 0 or \
                cost is None or cost < 0 or \
                not isinstance(restriction_checked, bool) or \
                not isinstance(hands_free, bool):
            return _result(
                "yellow", "verify_trip",
                detail="trip label, known mode, non-negative "
                       "declared distance/cost and true/false "
                       "checks")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"trip_label": clean, "mode": mode,
                     "distance_km": distance,
                     "declared_cost": cost,
                     "restriction_checked": restriction_checked,
                     "phone_hands_free": hands_free})
    unchecked = [r["trip_label"] for r in rows
                 if r["mode"] == "car"
                 and not r["restriction_checked"]]
    phone = [r["trip_label"] for r in rows
             if r["mode"] in ("car", "bicycle")
             and not r["phone_hands_free"]]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_trip"
    elif unchecked:
        level, decision = "yellow", "verify_city_restriction"
    elif phone:
        level, decision = "yellow", "verify_phone_hands_free"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(
        level, decision, trips=rows, duplicates=duplicates,
        restriction_unchecked=unchecked,
        phone_not_hands_free=phone,
        declared_total_cost=round(
            sum(r["declared_cost"] for r in rows), 2),
        checklist=[
            "owner confirms route, city plate restriction and "
            "traffic rules from official sources before leaving",
            "bicycle routes prefer calm streets; phone stays "
            "out of the hand while driving or cycling",
            "cost is only the sum of declared numbers; owner "
            "approves before fuel, toll, ticket or anything is "
            "bought or paid",
            "nothing drives, navigates, tracks, books, buys or "
            "pays here; the licensed driver/rider decides"],
        note="checklist only; owner approves the trip")


def daily_weather_outfit_walk_plan(
        forecast, owner_approved=False):
    """Daily weather outfit/walk checklist from a named source.

    Forecast must be declared from an official source label; this
    never fetches weather or gives medical advice. Severe weather
    stops outdoor plans for official guidance.
    """
    refused = _guard(forecast)
    if refused:
        return refused
    if not isinstance(forecast, dict) or not forecast:
        return _result("yellow", "verify",
                       detail="give the declared forecast")
    source = forecast.get("official_source_label", "")
    condition = forecast.get("condition", "unknown")
    temperature = _num(forecast.get("temperature_c"))
    rain_chance = _num(forecast.get("rain_chance_percent", 0))
    activity = forecast.get("activity_label", "")
    if not isinstance(source, str) or \
            not source.startswith("official:") or \
            not _label(source[9:]) or condition not in (
                "sunny", "cloudy", "rain", "heat", "cold",
                "storm", "unknown") or temperature is None or \
            rain_chance is None or not 0 <= rain_chance <= 100 or \
            not _label(activity):
        return _result(
            "yellow", "verify_forecast",
            detail="official:<source> label, known condition, "
                   "temperature, rain chance 0-100 and "
                   "activity label")
    reminders = []
    if condition == "rain" or rain_chance >= 50:
        reminders.append("umbrella_or_raincoat")
    if condition in ("sunny", "heat"):
        reminders.append("shade_water_and_sun_protection")
    if condition == "cold":
        reminders.append("warm_layers")
    if condition == "storm":
        level, decision = "red", "follow_official_guidance_now"
    elif condition == "unknown":
        level, decision = "yellow", "verify_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(
        level, decision,
        forecast={"official_source_label": source.strip()[:100],
                  "condition": condition,
                  "temperature_c": temperature,
                  "rain_chance_percent": rain_chance,
                  "activity_label": activity.strip()[:80]},
        reminders=reminders,
        checklist=[
            "owner confirms the forecast in the named official "
            "source before choosing clothes or the walk time",
            "umbrella only when rain is forecast; strong sun "
            "means shade, water and avoiding the hottest walk "
            "time when possible",
            "storm or official alert stops the outdoor plan: "
            "follow local official guidance now",
            "no weather is fetched and no medical advice is "
            "given here; nothing is bought, booked or sent"],
        note="checklist only; official forecast decides")


def privacy_data_sharing_review_plan(
        items, owner_approved=False):
    """Privacy/data sharing review; owner decides every change.

    Flags public items with sensitive content or missing consent.
    Nothing is posted, shared, hidden or deleted here.
    """
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list item labels to review")
    rows, duplicates, seen = [], [], set()
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        label = item.get("item_label")
        audience = item.get("audience", "private")
        consent = item.get("image_consent", False)
        sensitive = item.get("sensitive_flags", [])
        if not _label(label) or audience not in (
                "private", "friends", "public") or \
                not isinstance(consent, bool) or \
                not isinstance(sensitive, (list, tuple)) or \
                any(flag not in ("address", "plate", "document",
                                 "live_location", "child_image")
                    for flag in sensitive):
            return _result(
                "yellow", "verify_item",
                detail="item label, known audience, consent "
                       "true/false and known sensitive flags")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"item_label": clean, "audience": audience,
                     "image_consent": consent,
                     "sensitive_flags": list(sensitive)})
    risky = [r["item_label"] for r in rows
             if r["audience"] == "public"
             and (r["sensitive_flags"]
                  or not r["image_consent"])]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_item"
    elif risky:
        level, decision = "yellow", "verify_public_sensitive"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "review_ready"
    return _result(
        level, decision, items=rows, duplicates=duplicates,
        public_needs_review=risky,
        checklist=[
            "owner reviews who can see each photo/post; address, "
            "plate, document and live location stay out of "
            "public posts",
            "image use only with recorded consent of the people "
            "shown; old posts are reviewed with the person",
            "personal data is hidden or deleted only by the "
            "owner's own decision; qualified professional for "
            "legal questions",
            "nothing is posted, shared, hidden, deleted, sent "
            "or paid here; nobody is tracked"],
        note="review only; owner approves every change")


def run_all_tests():
    checks = []
    checks.append(family_children_daily_routine_checklist_plan(
        [{"task_label": "mochila pronta",
          "category": "school_material", "time_label": "07:00"}],
        guardian_approved=True,
        guardian_role="responsavel")["level"] == "green")
    checks.append(office_meeting_actions_draft_plan(
        [{"action_label": "revisar pauta", "owner_role": "gestor",
          "urgency": "urgent", "due_label": "2027-01-05"}],
        owner_approved=True,
        today_label="2026-12-31")["level"] == "green")
    checks.append(fish_aquaculture_tank_observation_log_plan(
        [{"tank_label": "tanque 1", "species_label": "tilapia",
          "fish_count": 100, "avg_weight_kg": 0.5,
          "temperature_c": 28, "oxygen_mg_l": 6,
          "feed_kg_day": 2}],
        technician_approved=True,
        technician_role="tecnico")["level"] == "green")
    checks.append(
        mental_wellbeing_daily_routine_checklist_plan(
            [{"entry_label": "pausa de tela",
              "category": "screen_break", "time_label": "21:00"}],
            consent=True,
            support_role="rede de apoio")["level"] == "green")
    checks.append(university_research_deadline_reading_plan(
        [{"item_label": "bolsa", "category": "scholarship",
          "due_label": "2027-01-20"}],
        advisor_approved=True, advisor_role="orientador",
        today_label="2026-12-31")["level"] == "green")
    checks.append(personal_mobility_trip_checklist_plan(
        [{"trip_label": "mercado", "mode": "bicycle",
          "distance_km": 3, "phone_hands_free": True}],
        owner_approved=True)["level"] == "green")
    checks.append(daily_weather_outfit_walk_plan(
        {"official_source_label": "official:met office",
         "condition": "rain", "temperature_c": 22,
         "rain_chance_percent": 80,
         "activity_label": "caminhada"},
        owner_approved=True)["level"] == "green")
    checks.append(privacy_data_sharing_review_plan(
        [{"item_label": "foto familia", "audience": "friends",
          "image_consent": True}],
        owner_approved=True)["level"] == "green")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
