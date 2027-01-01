"""Specific functions closing plan-template-only areas, batch by batch.

Increment 26 / batch A: family and children, office/administration,
fishing/aquaculture and mental wellbeing. Increment 27 / batch B:
university/research, personal mobility, daily weather and
privacy/data. Increment 28 / batch C: public services/citizenship,
environment/nature, sport/leisure/tourism and culture/media.
Increment 29 / batch D: world contexts, pregnancy/babies,
rehabilitation and worker ergonomics. Increment 30 / batch E:
food industry, textile, solar/batteries and municipal sanitation.
Increment 31 / batch F: ports/airports/terminals, rail/metro,
telecom/local networks and cooperatives/associations.
Increment 32 / batch G: insurance/family protection, real estate,
small-team human resources and freelance photography/video/design.
Plan/checklist/draft only:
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

__version__ = "3.1745.0"

__all__ = [
    "BATCH_A", "BATCH_B", "BATCH_C", "BATCH_D", "BATCH_E",
    "BATCH_F", "BATCH_G", "BATCH_H", "BATCH_I", "BATCH_J", "BATCH_K",
    "area_batches_catalog",
    "family_children_daily_routine_checklist_plan",
    "office_meeting_actions_draft_plan",
    "fish_aquaculture_tank_observation_log_plan",
    "mental_wellbeing_daily_routine_checklist_plan",
    "university_research_deadline_reading_plan",
    "personal_mobility_trip_checklist_plan",
    "daily_weather_outfit_walk_plan",
    "privacy_data_sharing_review_plan",
    "public_services_citizenship_deadline_plan",
    "environment_home_habits_observation_plan",
    "sport_leisure_tourism_activity_checklist_plan",
    "culture_media_creation_rights_draft_plan",
    "world_contexts_local_adaptation_plan",
    "pregnancy_baby_care_reminder_log_plan",
    "rehabilitation_prescribed_exercise_log_plan",
    "worker_ergonomics_workstation_check_plan",
    "food_industry_batch_quality_log_plan",
    "textile_garment_cutting_waste_plan",
    "solar_battery_generation_observation_plan",
    "municipal_sanitation_report_draft_plan",
    "ports_airports_terminal_trip_checklist_plan",
    "rail_metro_urban_route_plan",
    "telecom_local_network_observation_plan",
    "cooperative_assembly_minutes_cost_share_plan",
    "insurance_family_protection_policy_review_plan",
    "real_estate_purchase_sale_checklist_plan",
    "small_team_hr_schedule_records_plan",
    "photography_video_design_job_checklist_plan",
    "beekeeping_pollinators_agroforestry_plan",
    "preventive_veterinary_wellbeing_plan",
    "extreme_environment_robots_simulation_plan",
    "smart_cities_open_data_plan",
    "faith_community_neutral_logistics_plan",
    "bus_van_charter_transport_plan",
    "mental_health_routine_support_plan",
    "animal_shelter_adoption_care_plan",
    "home_gardening_compost_plan",
    "home_water_tank_leak_plan",
    "exam_language_study_plan",
    "civil_drone_inspection_mapping_plan",
    "city_upkeep_parks_lighting_plan",
    "university_lab_library_plan",
    "bereavement_inventory_family_plan",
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


BATCH_C = (
    {"area": "Serviços públicos e cidadania",
     "status": "increment_28_done",
     "function": "public_services_citizenship_deadline_plan"},
    {"area": "Meio ambiente e natureza",
     "status": "increment_28_done",
     "function": "environment_home_habits_observation_plan"},
    {"area": "Esporte, lazer e turismo",
     "status": "increment_28_done",
     "function": "sport_leisure_tourism_activity_checklist_plan"},
    {"area": "Cultura, mídia e criação",
     "status": "increment_28_done",
     "function": "culture_media_creation_rights_draft_plan"},
)

BATCH_D = (
    {"area": "Contextos do mundo (países e regiões)",
     "status": "increment_29_done",
     "function": "world_contexts_local_adaptation_plan"},
    {"area": "Gestação, bebês e primeira infância",
     "status": "increment_29_done",
     "function": "pregnancy_baby_care_reminder_log_plan"},
    {"area": "Reabilitação e fisioterapia supervisionada",
     "status": "increment_29_done",
     "function": "rehabilitation_prescribed_exercise_log_plan"},
    {"area": "Saúde do trabalhador e ergonomia",
     "status": "increment_29_done",
     "function": "worker_ergonomics_workstation_check_plan"},
)


BATCH_E = (
    {"area": "Indústria de alimentos e qualidade",
     "status": "increment_30_done",
     "function": "food_industry_batch_quality_log_plan"},
    {"area": "Têxtil, confecção e moda sustentável",
     "status": "increment_30_done",
     "function": "textile_garment_cutting_waste_plan"},
    {"area": "Energia solar, baterias e eficiência",
     "status": "increment_30_done",
     "function": "solar_battery_generation_observation_plan"},
    {"area": "Saneamento, água e resíduos municipais",
     "status": "increment_30_done",
     "function": "municipal_sanitation_report_draft_plan"},
)

BATCH_F = (
    {"area": "Portos, aeroportos e terminais de transporte",
     "status": "increment_31_done",
     "function": "ports_airports_terminal_trip_checklist_plan"},
    {"area": "Ferrovias, metrô e mobilidade urbana",
     "status": "increment_31_done",
     "function": "rail_metro_urban_route_plan"},
    {"area": "Telecomunicações e redes locais",
     "status": "increment_31_done",
     "function": "telecom_local_network_observation_plan"},
    {"area": "Cooperativas e associações",
     "status": "increment_31_done",
     "function": "cooperative_assembly_minutes_cost_share_plan"},
)


BATCH_G = (
    {"area": "Seguros e proteção familiar planejada",
     "status": "increment_32_done",
     "function": "insurance_family_protection_policy_review_plan"},
    {"area": "Imóveis, compra e venda planejada",
     "status": "increment_32_done",
     "function": "real_estate_purchase_sale_checklist_plan"},
    {"area": "Recursos humanos de pequenas equipes",
     "status": "increment_32_done",
     "function": "small_team_hr_schedule_records_plan"},
    {"area": "Fotografia, vídeo e design autônomos",
     "status": "increment_32_done",
     "function": "photography_video_design_job_checklist_plan"},
)


BATCH_H = (
    {"area": 'Apicultura, polinizadores e agrofloresta', "status": "increment_53_done", "function": 'beekeeping_pollinators_agroforestry_plan'},
    {"area": 'Veterinária preventiva e bem-estar animal', "status": "increment_53_done", "function": 'preventive_veterinary_wellbeing_plan'},
    {"area": 'Robôs subaquáticos, espaciais e ambientes extremos', "status": "increment_53_done", "function": 'extreme_environment_robots_simulation_plan'},
    {"area": 'Cidades inteligentes e dados abertos', "status": "increment_53_done", "function": 'smart_cities_open_data_plan'},
)

BATCH_I = (
    {"area": 'Comunidades de fé: logística neutra', "status": "increment_54_done", "function": 'faith_community_neutral_logistics_plan'},
    {"area": 'Transporte: ônibus, van e fretamento', "status": "increment_54_done", "function": 'bus_van_charter_transport_plan'},
    {"area": 'Saúde mental: rotina e rede de apoio', "status": "increment_54_done", "function": 'mental_health_routine_support_plan'},
    {"area": 'Animais: abrigo, adoção e cuidados', "status": "increment_54_done", "function": 'animal_shelter_adoption_care_plan'},
)

BATCH_J = (
    {"area": 'Jardinagem, hortas e compostagem doméstica', "status": "increment_55_done", "function": 'home_gardening_compost_plan'},
    {"area": 'Água em casa: caixa, vazamentos e economia', "status": "increment_55_done", "function": 'home_water_tank_leak_plan'},
    {"area": 'Estudos: concursos, idiomas e reforço', "status": "increment_55_done", "function": 'exam_language_study_plan'},
    {"area": 'Drones civis: inspeção e mapeamento autorizado', "status": "increment_55_done", "function": 'civil_drone_inspection_mapping_plan'},
)

BATCH_K = (
    {"area": 'Cidades: zeladoria, praças e iluminação', "status": "increment_56_done", "function": 'city_upkeep_parks_lighting_plan'},
    {"area": 'Universidades: laboratórios e bibliotecas', "status": "increment_56_done", "function": 'university_lab_library_plan'},
    {"area": 'Luto, inventário e organização familiar planejada', "status": "increment_56_done", "function": 'bereavement_inventory_family_plan'},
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
                   batch_c=[dict(row) for row in BATCH_C],
                   batch_d=[dict(row) for row in BATCH_D],
                   batch_e=[dict(row) for row in BATCH_E],
                   batch_f=[dict(row) for row in BATCH_F],
                   batch_g=[dict(row) for row in BATCH_G],
                   batch_h=[dict(row) for row in BATCH_H],
                   batch_i=[dict(row) for row in BATCH_I],
                   batch_j=[dict(row) for row in BATCH_J],
                   batch_k=[dict(row) for row in BATCH_K],
                   functions=[row["function"]
                              for row in BATCH_A + BATCH_B
                              + BATCH_C + BATCH_D + BATCH_E
                              + BATCH_F + BATCH_G + BATCH_H + BATCH_I + BATCH_J + BATCH_K],
                   note="batches A-K close forty-three "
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


def public_services_citizenship_deadline_plan(
        items, citizen_approved=False, today_label=""):
    """Public-service deadlines from named official sources only.

    The citizen does the service at the agency; no personal data
    is sent and nothing is submitted, scheduled or paid here.
    """
    refused = _guard(items, today_label)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list public-service labels")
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
        category = item.get("category", "document_renewal")
        agency = item.get("agency_label", "")
        source = item.get("official_source_label", "")
        due = item.get("due_label", "")
        documents = item.get("documents_label", "")
        protocol = item.get("protocol_label", "")
        if not _label(label) or category not in (
                "document_renewal", "tax_fee", "benefit",
                "appointment") or not _label(agency) or \
                not isinstance(source, str) or \
                not source.startswith("official:") or \
                not _label(source[9:]) or \
                (documents and not _label(documents)) or \
                (protocol and not _label(protocol)):
            return _result(
                "yellow", "verify_item",
                detail="item/agency/documents/protocol labels "
                       "only (no personal data), known category "
                       "and official:<source> label")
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
                     "agency_label": agency.strip()[:80],
                     "official_source_label": source.strip()[:100],
                     "due_label": due,
                     "documents_label": documents.strip()[:80]
                     if isinstance(documents, str) else "",
                     "protocol_label": protocol.strip()[:80]
                     if isinstance(protocol, str) else "",
                     "_due": due_date})
    overdue = [r["item_label"] for r in rows
               if today and r["_due"] and r["_due"] < today]
    for row in rows:
        row.pop("_due")
    if duplicates:
        level, decision = "yellow", "verify_duplicate_item"
    elif overdue:
        level, decision = "yellow", "verify_overdue_deadline"
    elif citizen_approved is not True:
        level, decision = "yellow", "needs_citizen_approval"
    else:
        level, decision = "green", "plan_ready"
    return _result(
        level, decision, items=rows, duplicates=duplicates,
        overdue=overdue,
        checklist=[
            "citizen confirms documents, deadlines, taxes and "
            "fees only on the named official agency source; "
            "stop if the site is not the official one",
            "record each protocol with date and agency as a "
            "label; no personal data is sent by this plan",
            "citizen approves and does the service at the "
            "agency; qualified professional for legal or tax "
            "questions",
            "nothing is submitted, scheduled, sent, bought or "
            "paid here"],
        note="plan only; citizen approves and attends")


def environment_home_habits_observation_plan(
        entries, owner_approved=False):
    """Home environment habits log from declared quantities.

    Totals are arithmetic on declared values only. Hazardous
    waste stops for special collection; no planet-saving promise.
    """
    refused = _guard(entries)
    if refused:
        return refused
    if not isinstance(entries, (list, tuple)) or not entries:
        return _result("yellow", "verify",
                       detail="list environment entry labels")
    rows, duplicates, seen = [], [], set()
    for entry in entries:
        if not isinstance(entry, dict):
            return _result("yellow", "verify",
                           detail="each entry is an object")
        label = entry.get("entry_label")
        category = entry.get("category", "recycling")
        quantity = _num(entry.get("declared_quantity", 0))
        unit = entry.get("unit", "items")
        condition = entry.get("condition", "normal")
        if not _label(label) or category not in (
                "energy", "water", "recycling", "plastic",
                "cleanup") or quantity is None or quantity < 0 or \
                unit not in ("kwh", "liters", "kg", "items") or \
                condition not in ("normal", "hazardous_waste",
                                  "unknown"):
            return _result(
                "yellow", "verify_entry",
                detail="entry label, known category/unit/"
                       "condition and non-negative declared "
                       "quantity")
        clean = label.strip()[:80]
        key = (clean.lower(), category)
        if key in seen:
            duplicates.append(clean)
        seen.add(key)
        rows.append({"entry_label": clean, "category": category,
                     "declared_quantity": quantity, "unit": unit,
                     "condition": condition})
    hazardous = [r["entry_label"] for r in rows
                 if r["condition"] == "hazardous_waste"]
    unknown = [r["entry_label"] for r in rows
               if r["condition"] == "unknown"]
    totals = {}
    for row in rows:
        key = row["category"] + ":" + row["unit"]
        totals[key] = round(totals.get(key, 0)
                            + row["declared_quantity"], 3)
    if hazardous:
        level, decision = "red", "special_collection_only"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_entry"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "log_ready"
    return _result(
        level, decision, entries=rows, duplicates=duplicates,
        hazardous=hazardous, unknown=unknown,
        declared_totals=totals,
        checklist=[
            "resident or group confirms monthly energy/water "
            "use, recycling separated by type and plastic "
            "reduction measured in shopping",
            "hazardous waste stops here and goes only to the "
            "official special collection; never mix it with "
            "household recycling",
            "cleanup mutirao only with gloves, water and a "
            "named supervisor; stop in strong rain or site risk",
            "no promise of saving the planet alone; nothing is "
            "discarded, bought, paid or sent here"],
        note="observation log only; owner approves habits")


def sport_leisure_tourism_activity_checklist_plan(
        activities, participant_approved=False,
        professional_role=""):
    """Sport/leisure/tourism activity checklist.

    Pain, dizziness or extreme heat stops the activity for a
    named professional. No training or medical prescription.
    """
    refused = _guard(activities, professional_role)
    if refused:
        return refused
    if not isinstance(activities, (list, tuple)) or \
            not activities:
        return _result("yellow", "verify",
                       detail="list activity labels")
    rows, duplicates, seen = [], [], set()
    for activity in activities:
        if not isinstance(activity, dict):
            return _result("yellow", "verify",
                           detail="each activity is an object")
        label = activity.get("activity_label")
        category = activity.get("category", "training")
        intensity = activity.get("intensity", "light")
        duration = _num(activity.get("duration_minutes", 0))
        water = activity.get("water_checked", False)
        route = activity.get("route_checked", False)
        condition = activity.get("condition", "normal")
        if not _label(label) or category not in (
                "training", "hike", "match", "trip") or \
                intensity not in ("light", "moderate", "high") or \
                duration is None or duration < 0 or \
                not isinstance(water, bool) or \
                not isinstance(route, bool) or \
                condition not in ("normal", "pain", "dizziness",
                                  "extreme_heat", "unknown"):
            return _result(
                "yellow", "verify_activity",
                detail="activity label, known category/intensity/"
                       "condition, non-negative duration and "
                       "true/false checks")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"activity_label": clean,
                     "category": category,
                     "intensity": intensity,
                     "duration_minutes": duration,
                     "water_checked": water,
                     "route_checked": route,
                     "condition": condition})
    stop = [r["activity_label"] for r in rows
            if r["condition"] in ("pain", "dizziness",
                                  "extreme_heat")]
    unknown = [r["activity_label"] for r in rows
               if r["condition"] == "unknown"]
    unchecked = [r["activity_label"] for r in rows
                 if not r["water_checked"]
                 or (r["category"] in ("hike", "trip")
                     and not r["route_checked"])]
    high = [r["activity_label"] for r in rows
            if r["intensity"] == "high"]
    if stop:
        level, decision = "red", "stop_seek_professional"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_activity"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif unchecked:
        level, decision = "yellow", "verify_water_route"
    elif high and not _label(professional_role):
        level, decision = "yellow", "needs_named_professional"
    elif participant_approved is not True:
        level, decision = "yellow", "needs_participant_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(
        level, decision, activities=rows,
        duplicates=duplicates, stop_now=stop, unknown=unknown,
        water_route_unchecked=unchecked,
        professional_role=professional_role.strip()[:80]
        if isinstance(professional_role, str) else "",
        checklist=[
            "participant confirms gradual training load, hike "
            "backpack, water, sun protection and route before "
            "leaving; match times agreed with friends",
            "pain, dizziness or extreme heat stops the "
            "activity now; a named qualified professional "
            "decides injury or health questions",
            "no training or medical prescription is given "
            "here; participant approves before anything is "
            "booked, bought or paid",
            "nothing is booked, bought, paid, sent or tracked "
            "here"],
        note="checklist only; participant approves activity")


def culture_media_creation_rights_draft_plan(
        projects, creator_approved=False):
    """Culture/media creation draft with rights/credit review.

    Missing or unknown permission stops use of another person's
    image/music/work. Nothing is published here.
    """
    refused = _guard(projects)
    if refused:
        return refused
    if not isinstance(projects, (list, tuple)) or not projects:
        return _result("yellow", "verify",
                       detail="list project labels")
    rows, duplicates, seen = [], [], set()
    for project in projects:
        if not isinstance(project, dict):
            return _result("yellow", "verify",
                           detail="each project is an object")
        label = project.get("project_label")
        category = project.get("category", "script")
        rights = project.get("rights_status", "unknown")
        credit = project.get("credit_label", "")
        when = project.get("date_label", "")
        if not _label(label) or category not in (
                "script", "book_club", "music", "image",
                "video") or rights not in (
                "own_work", "permission_recorded",
                "public_domain", "permission_missing",
                "unknown") or (credit and not _label(credit)):
            return _result(
                "yellow", "verify_project",
                detail="project/credit labels only, known "
                       "category and rights status")
        try:
            date.fromisoformat(when) if when else None
        except ValueError:
            return _result("yellow", "verify_date",
                           detail="date_label must be YYYY-MM-DD")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"project_label": clean,
                     "category": category,
                     "rights_status": rights,
                     "credit_label": credit.strip()[:80]
                     if isinstance(credit, str) else "",
                     "date_label": when})
    missing = [r["project_label"] for r in rows
               if r["rights_status"] in ("permission_missing",
                                         "unknown")]
    uncredited = [r["project_label"] for r in rows
                  if r["rights_status"] in (
                      "permission_recorded", "public_domain")
                  and not r["credit_label"]]
    if duplicates:
        level, decision = "yellow", "verify_duplicate_project"
    elif missing:
        level, decision = "yellow", "verify_permission"
    elif uncredited:
        level, decision = "yellow", "verify_author_credit"
    elif creator_approved is not True:
        level, decision = "yellow", "needs_creator_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(
        level, decision, projects=rows, duplicates=duplicates,
        permission_missing=missing, credit_missing=uncredited,
        checklist=[
            "creator confirms the script/creation draft does "
            "not copy another person's work; book club date "
            "and book agreed with the group",
            "image, music or work by another person only with "
            "recorded permission; author credit is registered "
            "before any use",
            "creator approves the draft and any publication "
            "outside this plan; qualified professional for "
            "legal rights questions",
            "nothing is published, sent, bought or paid here"],
        note="draft only; creator approves rights and credit")


def world_contexts_local_adaptation_plan(
        items, guide_approved=False, guide_role=""):
    """World-context local adaptation checklist.

    Plan is adapted to the declared place/season/local risk and a
    named official local source; never copies another country.
    Official alert or no water on route stops the plan.
    """
    refused = _guard(items, guide_role)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list place adaptation labels")
    rows, duplicates, seen = [], [], set()
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        label = item.get("place_label")
        season = item.get("season", "unknown")
        risk = item.get("local_risk", "unknown")
        source = item.get("official_source_label", "")
        supplies = item.get("supplies_label", "")
        water_rest = item.get("water_shade_rest_checked", False)
        condition = item.get("condition", "normal")
        if not _label(label) or season not in (
                "spring", "summer", "autumn", "winter",
                "dry_season", "rainy_season", "unknown") or \
                risk not in ("monsoon", "severe_winter",
                             "desert_heat", "flood",
                             "wildfire_smoke", "altitude",
                             "normal", "unknown") or \
                not isinstance(source, str) or \
                not source.startswith("official:") or \
                not _label(source[9:]) or \
                (supplies and not _label(supplies)) or \
                not isinstance(water_rest, bool) or \
                condition not in ("normal", "official_alert",
                                  "no_water_on_route",
                                  "unknown"):
            return _result(
                "yellow", "verify_item",
                detail="place/supplies labels only, known "
                       "season/risk/condition, official:<source> "
                       "label and water/shade/rest true/false")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"place_label": clean, "season": season,
                     "local_risk": risk,
                     "official_source_label": source.strip()[:100],
                     "supplies_label": supplies.strip()[:80]
                     if isinstance(supplies, str) else "",
                     "water_shade_rest_checked": water_rest,
                     "condition": condition})
    stop = [r["place_label"] for r in rows
            if r["condition"] in ("official_alert",
                                  "no_water_on_route")]
    unknown = [r["place_label"] for r in rows
               if r["season"] == "unknown"
               or r["local_risk"] == "unknown"
               or r["condition"] == "unknown"]
    unchecked = [r["place_label"] for r in rows
                 if r["local_risk"] in ("desert_heat", "monsoon",
                                        "severe_winter")
                 and not r["water_shade_rest_checked"]]
    if stop:
        level, decision = "red", "follow_local_official_alert"
    elif not _label(guide_role):
        level, decision = "yellow", "needs_named_local_guide"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_place"
    elif unknown:
        level, decision = "yellow", "verify_local_context"
    elif unchecked:
        level, decision = "yellow", "verify_water_shade_rest"
    elif guide_approved is not True:
        level, decision = "yellow", "needs_guide_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(
        level, decision, items=rows, duplicates=duplicates,
        stop_now=stop, unknown=unknown,
        water_shade_rest_unchecked=unchecked,
        guide_role=guide_role.strip()[:80]
        if isinstance(guide_role, str) else "",
        checklist=[
            "named local guide or responsible person confirms "
            "place, season and local risk; plan is adapted to "
            "the declared climate, never copied from another "
            "country",
            "documents and supplies kept dry or warm as the "
            "place requires; water, shade and rest breaks "
            "planned on dry or hot routes",
            "official local alert or no water on the route "
            "stops the plan now: follow named local official "
            "guidance",
            "nothing is booked, bought, paid, sent or tracked "
            "here; local law and official guidance decide"],
        note="checklist only; named local guide approves")


def pregnancy_baby_care_reminder_log_plan(
        entries, family_approved=False, professional_role=""):
    """Pregnancy/baby reminder and log labels only.

    No symptom, medicine, feeding or treatment advice. Bleeding,
    strong pain or baby fever stops for care now.
    """
    refused = _guard(entries, professional_role)
    if refused:
        return refused
    if not isinstance(entries, (list, tuple)) or not entries:
        return _result("yellow", "verify",
                       detail="list reminder/log labels")
    rows, duplicates, seen = [], [], set()
    for entry in entries:
        if not isinstance(entry, dict):
            return _result("yellow", "verify",
                           detail="each entry is an object")
        label = entry.get("entry_label")
        category = entry.get("category", "prenatal_appointment")
        when = entry.get("date_label", "")
        condition = entry.get("condition", "normal")
        if not _label(label) or category not in (
                "prenatal_appointment", "maternity_bag",
                "feeding_diaper_log", "safe_sleep",
                "vaccine_official", "postpartum_support") or \
                condition not in ("normal", "bleeding",
                                  "strong_pain", "baby_fever",
                                  "unknown"):
            return _result(
                "yellow", "verify_entry",
                detail="entry label only (no child name, "
                       "contact or document), known category "
                       "and condition")
        try:
            date.fromisoformat(when) if when else None
        except ValueError:
            return _result("yellow", "verify_date",
                           detail="date_label must be YYYY-MM-DD")
        clean = label.strip()[:80]
        key = (clean.lower(), category)
        if key in seen:
            duplicates.append(clean)
        seen.add(key)
        rows.append({"entry_label": clean, "category": category,
                     "date_label": when, "condition": condition})
    urgent = [r["entry_label"] for r in rows
              if r["condition"] in ("bleeding", "strong_pain",
                                    "baby_fever")]
    unknown = [r["entry_label"] for r in rows
               if r["condition"] == "unknown"]
    if urgent:
        level, decision = "red", "seek_care_now"
    elif not _label(professional_role):
        level, decision = "yellow", "needs_named_professional"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_entry"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif family_approved is not True:
        level, decision = "yellow", "needs_family_approval"
    else:
        level, decision = "green", "log_ready"
    return _result(
        level, decision, entries=rows, duplicates=duplicates,
        urgent=urgent, unknown=unknown,
        professional_role=professional_role.strip()[:80]
        if isinstance(professional_role, str) else "",
        checklist=[
            "family and named obstetrician or pediatrician "
            "confirm prenatal appointments, maternity bag, "
            "companion and transport; reminders never advise "
            "on symptoms or medicine",
            "feeding/diaper and safe-sleep records stay labels "
            "to show the pediatrician; vaccine dates only from "
            "a named official source",
            "bleeding, strong pain or baby fever stops here: "
            "seek care now; no diagnosis, dosage or treatment "
            "is given here",
            "no baby data leaves this plan; nothing is sent, "
            "scheduled, bought or paid here, nobody tracked"],
        note="reminder/log only; named professional guides, "
             "family approves")


def rehabilitation_prescribed_exercise_log_plan(
        sessions, therapist_approved=False, therapist_role=""):
    """Rehabilitation log of prescribed exercises only.

    Pain before/after is recorded for the therapist; load is
    never increased here. Pain increase, dizziness or a fall
    stops the exercise.
    """
    refused = _guard(sessions, therapist_role)
    if refused:
        return refused
    if not isinstance(sessions, (list, tuple)) or not sessions:
        return _result("yellow", "verify",
                       detail="list prescribed exercise labels")
    rows, duplicates, seen = [], [], set()
    for session in sessions:
        if not isinstance(session, dict):
            return _result("yellow", "verify",
                           detail="each session is an object")
        label = session.get("exercise_label")
        prescribed = session.get("prescribed_by_professional",
                                 False)
        before = _num(session.get("pain_before", 0))
        after = _num(session.get("pain_after", 0))
        support = session.get("support_checked", False)
        condition = session.get("condition", "normal")
        if not _label(label) or \
                not isinstance(prescribed, bool) or \
                before is None or not 0 <= before <= 10 or \
                after is None or not 0 <= after <= 10 or \
                not isinstance(support, bool) or \
                condition not in ("normal", "pain_increased",
                                  "dizziness", "fall",
                                  "unknown"):
            return _result(
                "yellow", "verify_session",
                detail="exercise label, prescribed/support "
                       "true/false, pain 0-10 and known "
                       "condition")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"exercise_label": clean,
                     "prescribed_by_professional": prescribed,
                     "pain_before": before, "pain_after": after,
                     "pain_delta": round(after - before, 2),
                     "support_checked": support,
                     "condition": condition})
    stop = [r["exercise_label"] for r in rows
            if r["condition"] in ("pain_increased", "dizziness",
                                  "fall")]
    unknown = [r["exercise_label"] for r in rows
               if r["condition"] == "unknown"]
    unprescribed = [r["exercise_label"] for r in rows
                    if not r["prescribed_by_professional"]]
    unsupported = [r["exercise_label"] for r in rows
                   if not r["support_checked"]]
    pain_up = [r["exercise_label"] for r in rows
               if r["pain_delta"] > 0]
    if stop:
        level, decision = "red", "stop_exercise_seek_therapist"
    elif not _label(therapist_role):
        level, decision = "yellow", "needs_named_therapist"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_exercise"
    elif unprescribed:
        level, decision = "yellow", "verify_prescription"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif unsupported:
        level, decision = "yellow", "verify_support_handrail"
    elif pain_up:
        level, decision = "yellow", "verify_pain_increase"
    elif therapist_approved is not True:
        level, decision = "yellow", "needs_therapist_approval"
    else:
        level, decision = "green", "log_ready"
    return _result(
        level, decision, sessions=rows, duplicates=duplicates,
        stop_now=stop, unknown=unknown,
        unprescribed=unprescribed, support_unchecked=unsupported,
        pain_increased=pain_up,
        therapist_role=therapist_role.strip()[:80]
        if isinstance(therapist_role, str) else "",
        checklist=[
            "only the exercise prescribed by the named "
            "physiotherapist, never increasing load on your "
            "own; support and handrail checked on the route",
            "pain before and after recorded as declared numbers "
            "to show the physiotherapist; home accessibility "
            "barriers listed for the professional",
            "pain increase, dizziness or a fall stops the "
            "exercise now; no diagnosis, prescription or "
            "treatment is given here",
            "nothing is scheduled, sent, bought or paid here; "
            "nobody is tracked"],
        note="log only; named physiotherapist approves "
             "exercises and progress")


def worker_ergonomics_workstation_check_plan(
        stations, employer_approved=False, professional_role=""):
    """Worker ergonomics workstation check; breaks never punish.

    Persistent pain or tingling stops for evaluation by a named
    occupational-health professional. No diagnosis here.
    """
    refused = _guard(stations, professional_role)
    if refused:
        return refused
    if not isinstance(stations, (list, tuple)) or not stations:
        return _result("yellow", "verify",
                       detail="list workstation labels")
    rows, duplicates, seen = [], [], set()
    for station in stations:
        if not isinstance(station, dict):
            return _result("yellow", "verify",
                           detail="each station is an object")
        label = station.get("station_label")
        setup = station.get("chair_screen_keyboard_checked",
                            False)
        feet = station.get("feet_support_checked", False)
        breaks = station.get("break_recorded", False)
        symptom = station.get("symptom", "none")
        if not _label(label) or \
                not isinstance(setup, bool) or \
                not isinstance(feet, bool) or \
                not isinstance(breaks, bool) or \
                symptom not in ("none", "mild_discomfort",
                                "persistent_pain", "tingling",
                                "unknown"):
            return _result(
                "yellow", "verify_station",
                detail="station label only (no worker name or "
                       "contact), true/false checks and known "
                       "symptom")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"station_label": clean,
                     "chair_screen_keyboard_checked": setup,
                     "feet_support_checked": feet,
                     "break_recorded": breaks,
                     "symptom": symptom})
    stop = [r["station_label"] for r in rows
            if r["symptom"] in ("persistent_pain", "tingling")]
    unknown = [r["station_label"] for r in rows
               if r["symptom"] == "unknown"]
    unchecked = [r["station_label"] for r in rows
                 if not r["chair_screen_keyboard_checked"]
                 or not r["feet_support_checked"]
                 or not r["break_recorded"]]
    if stop:
        level, decision = "red", "stop_seek_evaluation"
    elif not _label(professional_role):
        level, decision = "yellow", "needs_named_professional"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_station"
    elif unknown:
        level, decision = "yellow", "verify_symptom"
    elif unchecked:
        level, decision = "yellow", "verify_workstation_breaks"
    elif employer_approved is not True:
        level, decision = "yellow", "needs_employer_approval"
    else:
        level, decision = "green", "check_ready"
    return _result(
        level, decision, stations=rows, duplicates=duplicates,
        stop_now=stop, unknown=unknown, unchecked=unchecked,
        professional_role=professional_role.strip()[:80]
        if isinstance(professional_role, str) else "",
        checklist=[
            "chair, screen height, keyboard and feet support "
            "checked at the workstation; workplace exercise "
            "only with a qualified professional",
            "breaks and repetitive-strain symptoms recorded "
            "without punishing the worker; adjustments decided "
            "by employer and named occupational-health "
            "professional",
            "persistent pain or tingling stops here: seek "
            "evaluation; no diagnosis or treatment is given "
            "here",
            "nothing is bought, paid, sent or scheduled here; "
            "no worker is tracked or monitored"],
        note="check only; employer and named professional "
             "approve adjustments")


def food_industry_batch_quality_log_plan(
        batches, technician_approved=False, technician_role="",
        today_label=""):
    """Food-industry batch quality log from declared readings.

    Expired product, missing hygiene, water or refrigeration
    stops the planned line. Temperature outside the declared
    range alerts the named food technician; no food-safety
    certification or production command here.
    """
    refused = _guard(batches, technician_role, today_label)
    if refused:
        return refused
    if not isinstance(batches, (list, tuple)) or not batches:
        return _result("yellow", "verify",
                       detail="list batch labels")
    try:
        today = date.fromisoformat(today_label) if today_label \
            else None
    except ValueError:
        return _result("yellow", "verify_today",
                       detail="today_label must be YYYY-MM-DD")
    rows, duplicates, seen = [], [], set()
    for batch in batches:
        if not isinstance(batch, dict):
            return _result("yellow", "verify",
                           detail="each batch is an object")
        label = batch.get("batch_label")
        ingredient = batch.get("ingredient_label", "")
        temperature = _num(batch.get("chamber_temperature_c"))
        temp_min = _num(batch.get("declared_min_c"))
        temp_max = _num(batch.get("declared_max_c"))
        hygiene = batch.get("hygiene_checked", False)
        water_fridge = batch.get(
            "water_refrigeration_checked", False)
        expiry = batch.get("expiry_label", "")
        condition = batch.get("condition", "normal")
        if not _label(label) or not _label(ingredient) or \
                temperature is None or temp_min is None or \
                temp_max is None or temp_min > temp_max or \
                not isinstance(hygiene, bool) or \
                not isinstance(water_fridge, bool) or \
                condition not in ("normal", "expired_product",
                                  "no_hygiene", "no_water",
                                  "no_refrigeration", "unknown"):
            return _result(
                "yellow", "verify_batch",
                detail="batch/ingredient labels, declared "
                       "temperature range with min <= max, "
                       "true/false checks and known condition")
        try:
            expiry_date = date.fromisoformat(expiry) \
                if expiry else None
        except ValueError:
            return _result("yellow", "verify_expiry",
                           detail="expiry_label must be "
                                  "YYYY-MM-DD")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "batch_label": clean,
            "ingredient_label": ingredient.strip()[:80],
            "chamber_temperature_c": temperature,
            "declared_min_c": temp_min,
            "declared_max_c": temp_max,
            "hygiene_checked": hygiene,
            "water_refrigeration_checked": water_fridge,
            "expiry_label": expiry, "condition": condition,
            "_expiry": expiry_date})
    stop = [r["batch_label"] for r in rows
            if r["condition"] in ("expired_product", "no_hygiene",
                                  "no_water", "no_refrigeration")
            or (today and r["_expiry"] and r["_expiry"] < today)]
    unknown = [r["batch_label"] for r in rows
               if r["condition"] == "unknown"]
    out_range = [r["batch_label"] for r in rows
                 if not r["declared_min_c"]
                 <= r["chamber_temperature_c"]
                 <= r["declared_max_c"]]
    unchecked = [r["batch_label"] for r in rows
                 if not r["hygiene_checked"]
                 or not r["water_refrigeration_checked"]]
    for row in rows:
        row.pop("_expiry")
    if stop:
        level, decision = "red", "stop_line_call_technician"
    elif not _label(technician_role):
        level, decision = "yellow", "needs_named_technician"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_batch"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif out_range:
        level, decision = "yellow", "verify_temperature_range"
    elif unchecked:
        level, decision = "yellow", "verify_hygiene_water_fridge"
    elif technician_approved is not True:
        level, decision = "yellow", "needs_technician_approval"
    else:
        level, decision = "green", "log_ready"
    return _result(
        level, decision, batches=rows, duplicates=duplicates,
        stop_now=stop, unknown=unknown,
        temperature_out_of_range=out_range, unchecked=unchecked,
        technician_role=technician_role.strip()[:80]
        if isinstance(technician_role, str) else "",
        checklist=[
            "each batch stays traceable to its ingredient "
            "label; named food technician confirms good "
            "practices and chamber/freezer temperatures",
            "temperature outside the declared range alerts the "
            "responsible technician; expired product stays out "
            "of production and sale",
            "missing hygiene, water or refrigeration stops the "
            "planned line now; no food-safety certification, "
            "recipe or dosage is given here",
            "nothing is produced, sold, bought, paid or sent "
            "here; the named technician approves production"],
        note="quality log only; named technician approves")


def textile_garment_cutting_waste_plan(
        items, workshop_approved=False):
    """Textile cutting plan from declared fabric quantities.

    Fabric needed/remaining is arithmetic on declared metres.
    Pattern not matching the fabric stops the cut; leftovers are
    recorded for reuse, never automatic waste.
    """
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list fabric/garment labels")
    rows, duplicates, seen = [], [], set()
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        label = item.get("fabric_label")
        composition = item.get("composition_label", "")
        available = _num(item.get("meters_available"))
        pieces = _num(item.get("pieces"))
        per_piece = _num(item.get("meters_per_piece"))
        reuse = item.get("leftover_reuse_label", "")
        pattern = item.get("pattern_matches_fabric", False)
        sewing = item.get("sewing_checked", False)
        condition = item.get("condition", "normal")
        if not _label(label) or not _label(composition) or \
                available is None or available < 0 or \
                pieces is None or pieces < 0 or \
                per_piece is None or per_piece < 0 or \
                (reuse and not _label(reuse)) or \
                not isinstance(pattern, bool) or \
                not isinstance(sewing, bool) or \
                condition not in ("normal", "pattern_mismatch",
                                  "unknown"):
            return _result(
                "yellow", "verify_item",
                detail="fabric/composition labels, "
                       "non-negative declared metres/pieces, "
                       "true/false checks and known condition")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        needed = round(pieces * per_piece, 3)
        rows.append({
            "fabric_label": clean,
            "composition_label": composition.strip()[:80],
            "meters_available": available, "pieces": pieces,
            "meters_per_piece": per_piece,
            "declared_meters_needed": needed,
            "declared_meters_remaining": round(
                available - needed, 3),
            "leftover_reuse_label": reuse.strip()[:80]
            if isinstance(reuse, str) else "",
            "pattern_matches_fabric": pattern,
            "sewing_checked": sewing, "condition": condition})
    stop = [r["fabric_label"] for r in rows
            if r["condition"] == "pattern_mismatch"
            or not r["pattern_matches_fabric"]]
    unknown = [r["fabric_label"] for r in rows
               if r["condition"] == "unknown"]
    short = [r["fabric_label"] for r in rows
             if r["declared_meters_remaining"] < 0]
    unchecked = [r["fabric_label"] for r in rows
                 if not r["sewing_checked"]]
    if stop:
        level, decision = "red", "stop_cutting_verify_pattern"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_fabric"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif short:
        level, decision = "yellow", "verify_fabric_shortage"
    elif unchecked:
        level, decision = "yellow", "verify_sewing_before_delivery"
    elif workshop_approved is not True:
        level, decision = "yellow", "needs_workshop_approval"
    else:
        level, decision = "green", "plan_ready"
    return _result(
        level, decision, items=rows, duplicates=duplicates,
        stop_now=stop, unknown=unknown, fabric_short=short,
        sewing_unchecked=unchecked,
        checklist=[
            "seamstress or workshop confirms composition, "
            "metres per piece and sizes before any cut; "
            "arithmetic uses declared numbers only",
            "pattern measure not matching the fabric stops the "
            "cut now; sewing is checked before delivery",
            "leftovers are recorded for reuse, never automatic "
            "waste; no price, sale or savings promise here",
            "nothing is cut, sewn, bought, sold, paid or sent "
            "here; workshop approves cut and quality"],
        note="cutting plan only; workshop approves")


def solar_battery_generation_observation_plan(
        entries, installer_approved=False, installer_role=""):
    """Solar/battery observation log from declared readings.

    Generation share is arithmetic on declared kWh only, with
    no savings promise. Exposed wire, burning smell or swollen
    battery stops for the named electrician/installer; visual
    inspection only, never roof or electrical work here.
    """
    refused = _guard(entries, installer_role)
    if refused:
        return refused
    if not isinstance(entries, (list, tuple)) or not entries:
        return _result("yellow", "verify",
                       detail="list solar system labels")
    rows, duplicates, seen = [], [], set()
    for entry in entries:
        if not isinstance(entry, dict):
            return _result("yellow", "verify",
                           detail="each entry is an object")
        label = entry.get("system_label")
        consumption = _num(
            entry.get("monthly_consumption_kwh"))
        generation = _num(entry.get("monthly_generation_kwh"))
        battery = _num(entry.get("battery_percent", 0))
        visual = entry.get("visual_inspection_checked", False)
        condition = entry.get("condition", "normal")
        if not _label(label) or consumption is None or \
                consumption < 0 or generation is None or \
                generation < 0 or battery is None or \
                not 0 <= battery <= 100 or \
                not isinstance(visual, bool) or \
                condition not in ("normal", "exposed_wire",
                                  "burning_smell",
                                  "swollen_battery", "unknown"):
            return _result(
                "yellow", "verify_entry",
                detail="system label, non-negative declared "
                       "kWh, battery 0-100, visual check "
                       "true/false and known condition")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "system_label": clean,
            "monthly_consumption_kwh": consumption,
            "monthly_generation_kwh": generation,
            "declared_generation_share_percent": round(
                100 * generation / consumption, 2)
            if consumption else None,
            "battery_percent": battery,
            "visual_inspection_checked": visual,
            "condition": condition})
    stop = [r["system_label"] for r in rows
            if r["condition"] in ("exposed_wire", "burning_smell",
                                  "swollen_battery")]
    unknown = [r["system_label"] for r in rows
               if r["condition"] == "unknown"]
    unchecked = [r["system_label"] for r in rows
                 if not r["visual_inspection_checked"]]
    if stop:
        level, decision = "red", "stop_call_installer_now"
    elif not _label(installer_role):
        level, decision = "yellow", "needs_named_installer"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_system"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif unchecked:
        level, decision = "yellow", "verify_visual_inspection"
    elif installer_approved is not True:
        level, decision = "yellow", "needs_installer_approval"
    else:
        level, decision = "green", "log_ready"
    return _result(
        level, decision, entries=rows, duplicates=duplicates,
        stop_now=stop, unknown=unknown,
        visual_unchecked=unchecked,
        installer_role=installer_role.strip()[:80]
        if isinstance(installer_role, str) else "",
        checklist=[
            "owner records monthly consumption and daily/"
            "monthly solar generation; share is arithmetic on "
            "declared numbers, never a savings promise",
            "cleaning and inspection are visual only, without "
            "climbing on the roof; any electrical work stays "
            "with the named electrician or installer",
            "exposed wire, burning smell or swollen battery "
            "stops here: call the named installer now, touch "
            "nothing electrical",
            "nothing is installed, switched, bought, paid or "
            "sent here; named installer approves any "
            "electrical change"],
        note="observation log only; named installer approves")


def municipal_sanitation_report_draft_plan(
        reports, resident_approved=False):
    """Municipal sanitation report draft; resident approves.

    Street/reference labels only, never exposing a resident.
    Open sewage near a school stops for the official agency
    now; nothing is reported or sent by this plan.
    """
    refused = _guard(reports)
    if refused:
        return refused
    if not isinstance(reports, (list, tuple)) or not reports:
        return _result("yellow", "verify",
                       detail="list sanitation report labels")
    rows, duplicates, seen = [], [], set()
    for report in reports:
        if not isinstance(report, dict):
            return _result("yellow", "verify",
                           detail="each report is an object")
        label = report.get("report_label")
        category = report.get("category", "street_leak")
        reference = report.get("street_reference_label", "")
        agency = report.get("agency_label", "")
        protocol = report.get("protocol_label", "")
        condition = report.get("condition", "normal")
        if not _label(label) or category not in (
                "street_leak", "clogged_drain", "grease_trap",
                "waste_collection") or not _label(reference) or \
                not _label(agency) or \
                (protocol and not _label(protocol)) or \
                condition not in (
                    "normal", "open_sewage_near_school",
                    "unknown"):
            return _result(
                "yellow", "verify_report",
                detail="report/street-reference/agency labels "
                       "only (no resident name or contact), "
                       "known category and condition")
        clean = label.strip()[:80]
        key = (clean.lower(), category)
        if key in seen:
            duplicates.append(clean)
        seen.add(key)
        rows.append({
            "report_label": clean, "category": category,
            "street_reference_label": reference.strip()[:80],
            "agency_label": agency.strip()[:80],
            "protocol_label": protocol.strip()[:80]
            if isinstance(protocol, str) else "",
            "condition": condition})
    urgent = [r["report_label"] for r in rows
              if r["condition"] == "open_sewage_near_school"]
    unknown = [r["report_label"] for r in rows
               if r["condition"] == "unknown"]
    if urgent:
        level, decision = "red", "notify_official_agency_now"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_report"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif resident_approved is not True:
        level, decision = "yellow", "needs_resident_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(
        level, decision, reports=rows, duplicates=duplicates,
        urgent=urgent, unknown=unknown,
        checklist=[
            "resident or association confirms leak, clogged "
            "drain, grease trap or collection problem with "
            "street and reference, without exposing any "
            "resident",
            "protocol is recorded as a label and followed "
            "until the responsible agency answers; drain map "
            "updates only from confirmed reports",
            "open sewage near a school stops here: notify the "
            "official agency now through its official channel",
            "nothing is reported, sent, scheduled, bought or "
            "paid here; resident or association approves the "
            "report to the agency"],
        note="report draft only; resident approves")


def ports_airports_terminal_trip_checklist_plan(
        trips, traveler_approved=False, today_label=""):
    """Port/airport/terminal trip checklist; traveler approves.

    Document labels and expiry dates only, never document numbers.
    Expired document or name different from the ticket stops the
    plan; nothing is booked, checked in, bought or paid here and
    no ship, aircraft or vehicle is commanded.
    """
    refused = _guard(trips, today_label)
    if refused:
        return refused
    if not isinstance(trips, (list, tuple)) or not trips:
        return _result("yellow", "verify",
                       detail="list terminal trip labels")
    try:
        today = date.fromisoformat(today_label) if today_label \
            else None
    except ValueError:
        return _result("yellow", "verify_today",
                       detail="today_label must be YYYY-MM-DD")
    rows, duplicates, seen = [], [], set()
    for trip in trips:
        if not isinstance(trip, dict):
            return _result("yellow", "verify",
                           detail="each trip is an object")
        label = trip.get("trip_label")
        terminal = trip.get("terminal_type", "airport")
        document = trip.get("document_label", "")
        expiry = trip.get("document_expiry_label", "")
        name_matches = trip.get("name_matches_ticket", False)
        accessibility = trip.get("accessibility_checked", False)
        arrival = trip.get("arrival_time_label", "")
        delay = _num(trip.get("declared_delay_minutes", 0))
        condition = trip.get("condition", "normal")
        if not _label(label) or terminal not in (
                "port", "airport", "bus_terminal",
                "train_terminal") or not _label(document) or \
                not isinstance(name_matches, bool) or \
                not isinstance(accessibility, bool) or \
                (arrival and not _time_ok(arrival)) or \
                delay is None or delay < 0 or condition not in (
                    "normal", "document_expired",
                    "name_mismatch", "connection_at_risk",
                    "unknown"):
            return _result(
                "yellow", "verify_trip",
                detail="trip/document labels only (never a "
                       "document number), known terminal and "
                       "condition, true/false checks and HH:MM "
                       "arrival when given")
        try:
            expiry_date = date.fromisoformat(expiry) \
                if expiry else None
        except ValueError:
            return _result("yellow", "verify_expiry",
                           detail="document_expiry_label must "
                                  "be YYYY-MM-DD")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "trip_label": clean, "terminal_type": terminal,
            "document_label": document.strip()[:80],
            "document_expiry_label": expiry,
            "name_matches_ticket": name_matches,
            "accessibility_checked": accessibility,
            "arrival_time_label": arrival,
            "declared_delay_minutes": delay,
            "condition": condition, "_expiry": expiry_date})
    stop = [r["trip_label"] for r in rows
            if r["condition"] in ("document_expired",
                                  "name_mismatch")
            or not r["name_matches_ticket"]
            or (today and r["_expiry"] and r["_expiry"] < today)]
    unknown = [r["trip_label"] for r in rows
               if r["condition"] == "unknown"]
    at_risk = [r["trip_label"] for r in rows
               if r["condition"] == "connection_at_risk"]
    unchecked = [r["trip_label"] for r in rows
                 if not r["accessibility_checked"]]
    for row in rows:
        row.pop("_expiry")
    if stop:
        level, decision = "red", "stop_fix_document_or_name"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_trip"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif at_risk:
        level, decision = "yellow", "verify_connection"
    elif unchecked:
        level, decision = "yellow", "verify_accessible_route"
    elif traveler_approved is not True:
        level, decision = "yellow", "needs_traveler_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(
        level, decision, trips=rows, duplicates=duplicates,
        stop_now=stop, unknown=unknown,
        connection_at_risk=at_risk,
        accessibility_unchecked=unchecked,
        checklist=[
            "traveler confirms documents and arrival time "
            "before leaving home, with the accessible route "
            "through the terminal planned with spare time",
            "expired document or name different from the "
            "ticket stops here: fix it with the issuing "
            "agency or carrier before travelling",
            "delays and connections are recorded as declared "
            "labels for a later refund request decided by "
            "the carrier; document numbers never enter "
            "this plan",
            "nothing is booked, checked in, bought, paid or "
            "sent here; no ship, aircraft, train or vehicle "
            "is commanded, and the licensed crew decides"],
        note="checklist only; traveler approves documents "
             "and arrival time")


def rail_metro_urban_route_plan(
        legs, passenger_approved=False):
    """Rail/metro/urban route plan from official sources only.

    Transfer buffer and declared crowding are arithmetic/labels.
    An officially announced closure stops that line; nothing
    navigates, tracks, books or pays here and no train or metro
    is ever commanded.
    """
    refused = _guard(legs)
    if refused:
        return refused
    if not isinstance(legs, (list, tuple)) or not legs:
        return _result("yellow", "verify",
                       detail="list route leg labels")
    rows, duplicates, seen = [], [], set()
    for leg in legs:
        if not isinstance(leg, dict):
            return _result("yellow", "verify",
                           detail="each leg is an object")
        label = leg.get("leg_label")
        mode = leg.get("mode", "metro")
        source = leg.get("official_source_label", "")
        transfer = _num(leg.get("transfer_buffer_minutes", 0))
        crowding = leg.get("crowding", "normal")
        alternative = leg.get("alternative_label", "")
        condition = leg.get("condition", "normal")
        if not _label(label) or mode not in (
                "metro", "train", "bus", "walk") or \
                not isinstance(source, str) or \
                not source.startswith("official:") or \
                not _label(source[9:]) or transfer is None or \
                transfer < 0 or crowding not in (
                    "calm", "normal", "peak", "unknown") or \
                (alternative and not _label(alternative)) or \
                condition not in ("normal", "line_closed",
                                  "works_announced", "unknown"):
            return _result(
                "yellow", "verify_leg",
                detail="leg/alternative labels only, known "
                       "mode/crowding/condition, official:"
                       "<source> label and non-negative "
                       "transfer buffer")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "leg_label": clean, "mode": mode,
            "official_source_label": source.strip()[:100],
            "transfer_buffer_minutes": transfer,
            "crowding": crowding,
            "alternative_label": alternative.strip()[:80]
            if isinstance(alternative, str) else "",
            "condition": condition})
    closed = [r["leg_label"] for r in rows
              if r["condition"] == "line_closed"]
    unknown = [r["leg_label"] for r in rows
               if r["condition"] == "unknown"
               or r["crowding"] == "unknown"]
    works = [r["leg_label"] for r in rows
             if r["condition"] == "works_announced"]
    tight = [r["leg_label"] for r in rows
             if r["mode"] in ("metro", "train", "bus")
             and r["transfer_buffer_minutes"] < 5]
    if closed:
        level, decision = "red", "stop_line_closed_official"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_leg"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif works:
        level, decision = "yellow", "verify_official_works"
    elif tight:
        level, decision = "yellow", "verify_transfer_buffer"
    elif passenger_approved is not True:
        level, decision = "yellow", "needs_passenger_approval"
    else:
        level, decision = "green", "plan_ready"
    return _result(
        level, decision, legs=rows, duplicates=duplicates,
        closed=closed, unknown=unknown, works=works,
        tight_transfer=tight,
        declared_total_transfer_minutes=round(
            sum(r["transfer_buffer_minutes"] for r in rows), 2),
        checklist=[
            "passenger confirms the metro/bus route, "
            "transfer with spare time and peak-hour "
            "alternative only from the named official "
            "source",
            "officially announced closure stops that line "
            "here: follow the operator guidance and use "
            "the declared alternative route",
            "crowding is a declared label for choosing the "
            "hour, never live tracking of the passenger",
            "nothing navigates, tracks, books, buys or pays "
            "here; no train, metro or bus is commanded, "
            "and the licensed operator decides"],
        note="route plan only; passenger approves route "
             "and hour")


def telecom_local_network_observation_plan(
        entries, owner_approved=False):
    """Local network observation log from declared readings.

    Plan versus measured speed is arithmetic on declared
    numbers. An unknown connected device stops the plan for
    the owner; passwords are labels in a vault, never values.
    No network is accessed or changed here.
    """
    refused = _guard(entries)
    if refused:
        return refused
    if not isinstance(entries, (list, tuple)) or not entries:
        return _result("yellow", "verify",
                       detail="list network entry labels")
    rows, duplicates, seen = [], [], set()
    for entry in entries:
        if not isinstance(entry, dict):
            return _result("yellow", "verify",
                           detail="each entry is an object")
        label = entry.get("entry_label")
        plan = _num(entry.get("declared_plan_mbps"))
        measured = _num(entry.get("declared_measured_mbps"))
        drops = _num(entry.get("declared_drops", 0))
        devices = _num(entry.get("declared_devices", 0))
        vault_checked = entry.get("vault_checked", False)
        protocol = entry.get("protocol_label", "")
        condition = entry.get("condition", "normal")
        if not _label(label) or plan is None or plan < 0 or \
                measured is None or measured < 0 or \
                drops is None or drops < 0 or \
                devices is None or devices < 0 or \
                not isinstance(vault_checked, bool) or \
                (protocol and not _label(protocol)) or \
                condition not in ("normal", "unknown_device",
                                  "repeated_drops", "unknown"):
            return _result(
                "yellow", "verify_entry",
                detail="entry/protocol labels only (never a "
                       "password value), non-negative declared "
                       "readings and a known condition")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "entry_label": clean,
            "declared_plan_mbps": plan,
            "declared_measured_mbps": measured,
            "declared_speed_share_percent":
                round(100 * measured / plan, 2) if plan
                else None,
            "declared_drops": drops,
            "declared_devices": devices,
            "vault_checked": vault_checked,
            "protocol_label": protocol.strip()[:80]
            if isinstance(protocol, str) else "",
            "condition": condition})
    stop = [r["entry_label"] for r in rows
            if r["condition"] == "unknown_device"]
    unknown = [r["entry_label"] for r in rows
               if r["condition"] == "unknown"]
    drops = [r["entry_label"] for r in rows
             if r["condition"] == "repeated_drops"
             or r["declared_drops"] > 0]
    no_vault = [r["entry_label"] for r in rows
                if not r["vault_checked"]]
    if stop:
        level, decision = "red", "stop_unknown_device_owner"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_entry"
    elif unknown:
        level, decision = "yellow", "verify_condition"
    elif drops:
        level, decision = "yellow", "verify_drops_protocol"
    elif no_vault:
        level, decision = "yellow", "verify_vault_checked"
    elif owner_approved is not True:
        level, decision = "yellow", "needs_owner_approval"
    else:
        level, decision = "green", "log_ready"
    return _result(
        level, decision, entries=rows, duplicates=duplicates,
        stop_now=stop, unknown=unknown, drops=drops,
        vault_unchecked=no_vault,
        checklist=[
            "network owner compares declared measured speed "
            "with the contracted plan and records drops by "
            "hour for a complaint with protocol label",
            "unknown device connected stops here: the owner "
            "checks the router list and changes the strong "
            "password kept in a vault, never written here",
            "plan or password change is approved by the "
            "network owner; provider technician decides "
            "line faults",
            "no network is accessed, scanned or changed "
            "here; nothing is bought, paid or sent, and "
            "nobody is tracked"],
        note="observation log only; network owner approves")


def cooperative_assembly_minutes_cost_share_plan(
        items, assembly_approved=False):
    """Cooperative assembly minutes and cost-share draft.

    Quorum, vote totals and cost share are arithmetic on
    declared numbers; who voted how is never recorded. No
    quorum stops the vote; nothing is paid or sent here.
    """
    refused = _guard(items)
    if refused:
        return refused
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify",
                       detail="list assembly item labels")
    rows, duplicates, seen = [], [], set()
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify",
                           detail="each item is an object")
        label = item.get("item_label")
        category = item.get("category", "agenda")
        present = _num(item.get("declared_present", 0))
        quorum = _num(item.get("declared_quorum", 0))
        votes_for = _num(item.get("declared_votes_for", 0))
        votes_against = _num(
            item.get("declared_votes_against", 0))
        abstentions = _num(item.get("declared_abstentions", 0))
        total_cost = _num(item.get("declared_total_cost", 0))
        members = _num(item.get("declared_members", 0))
        minutes_read = item.get("minutes_read_back", False)
        if not _label(label) or category not in (
                "agenda", "vote", "cost_share",
                "minutes") or any(
                    value is None or value < 0 for value in (
                        present, quorum, votes_for,
                        votes_against, abstentions,
                        total_cost, members)) or \
                not isinstance(minutes_read, bool):
            return _result(
                "yellow", "verify_item",
                detail="item label only (never who voted how), "
                       "known category and non-negative "
                       "declared numbers")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "item_label": clean, "category": category,
            "declared_present": present,
            "declared_quorum": quorum,
            "declared_votes_for": votes_for,
            "declared_votes_against": votes_against,
            "declared_abstentions": abstentions,
            "declared_votes_total": round(
                votes_for + votes_against + abstentions, 2),
            "declared_total_cost": total_cost,
            "declared_members": members,
            "declared_share_per_member":
                round(total_cost / members, 2) if members
                else None,
            "minutes_read_back": minutes_read})
    no_quorum = [r["item_label"] for r in rows
                 if r["category"] == "vote"
                 and r["declared_present"]
                 < r["declared_quorum"]]
    over_votes = [r["item_label"] for r in rows
                  if r["category"] == "vote"
                  and r["declared_votes_total"]
                  > r["declared_present"]]
    unread = [r["item_label"] for r in rows
              if r["category"] == "minutes"
              and not r["minutes_read_back"]]
    no_members = [r["item_label"] for r in rows
                  if r["category"] == "cost_share"
                  and not r["declared_members"]]
    if no_quorum:
        level, decision = "red", "stop_vote_no_quorum"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_item"
    elif over_votes:
        level, decision = "yellow", "verify_vote_total"
    elif unread:
        level, decision = "yellow", "verify_minutes_read_back"
    elif no_members:
        level, decision = "yellow", "verify_member_count"
    elif assembly_approved is not True:
        level, decision = "yellow", "needs_assembly_approval"
    else:
        level, decision = "green", "draft_ready"
    return _result(
        level, decision, items=rows, duplicates=duplicates,
        no_quorum=no_quorum, votes_over_present=over_votes,
        minutes_unread=unread, cost_share_no_members=no_members,
        checklist=[
            "assembly confirms agenda, present members and "
            "statute quorum before any vote; simple minutes "
            "are read back and approved by those present",
            "no quorum stops the vote here; vote totals are "
            "counted without exposing who voted against",
            "cost share is arithmetic on declared numbers "
            "and must add up to the declared total cost; "
            "assembly approves minutes and cost share",
            "nothing is paid, charged, sent or signed here; "
            "qualified professional for statute or tax "
            "questions"],
        note="minutes/cost-share draft only; assembly "
             "approves")



def insurance_family_protection_policy_review_plan(
        policies, family_approved=False, broker_role="",
        today_label=""):
    """Insurance/family-protection policy review checklist.

    Coverage and exclusions are labels read before signing; a
    promised coverage that is not written in the policy stops
    the plan. The named broker/insurer explains the policy;
    nothing is contracted, claimed or paid here.
    """
    refused = _guard(policies, broker_role, today_label)
    if refused:
        return refused
    if not isinstance(policies, (list, tuple)) or not policies:
        return _result("yellow", "verify",
                       detail="list policy labels")
    try:
        today = date.fromisoformat(today_label) if today_label \
            else None
    except ValueError:
        return _result("yellow", "verify_today",
                       detail="today_label must be YYYY-MM-DD")
    rows, duplicates, seen = [], [], set()
    for policy in policies:
        if not isinstance(policy, dict):
            return _result("yellow", "verify",
                           detail="each policy is an object")
        label = policy.get("policy_label")
        category = policy.get("category", "home")
        coverage = policy.get("coverage_label", "")
        exclusions_read = policy.get("exclusions_read", False)
        inventory = policy.get(
            "inventory_photo_checked", False)
        offsite = policy.get("inventory_offsite_checked", False)
        written = policy.get(
            "promised_coverage_written", True)
        premium = _num(policy.get("declared_premium", 0))
        renewal = policy.get("renewal_label", "")
        if not _label(label) or category not in (
                "home", "auto", "health", "life", "travel",
                "other") or (coverage
                             and not _label(coverage)) or \
                not isinstance(exclusions_read, bool) or \
                not isinstance(inventory, bool) or \
                not isinstance(offsite, bool) or \
                not isinstance(written, bool) or \
                premium is None or premium < 0:
            return _result(
                "yellow", "verify_policy",
                detail="policy/coverage labels only (never a "
                       "policy number), known category, "
                       "true/false checks and non-negative "
                       "declared premium")
        try:
            renewal_date = date.fromisoformat(renewal) \
                if renewal else None
        except ValueError:
            return _result("yellow", "verify_renewal",
                           detail="renewal_label must be "
                                  "YYYY-MM-DD")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "policy_label": clean, "category": category,
            "coverage_label": coverage.strip()[:80]
            if coverage else "",
            "exclusions_read": exclusions_read,
            "inventory_photo_checked": inventory,
            "inventory_offsite_checked": offsite,
            "promised_coverage_written": written,
            "declared_premium": premium,
            "renewal_label": renewal,
            "_renewal": renewal_date})
    stop = [r["policy_label"] for r in rows
            if not r["promised_coverage_written"]]
    expired = [r["policy_label"] for r in rows
               if today and r["_renewal"]
               and r["_renewal"] < today]
    unread = [r["policy_label"] for r in rows
              if not r["exclusions_read"]]
    no_inventory = [r["policy_label"] for r in rows
                    if not r["inventory_photo_checked"]
                    or not r["inventory_offsite_checked"]]
    for row in rows:
        row.pop("_renewal")
    if stop:
        level, decision = "red", "stop_coverage_not_written"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_policy"
    elif expired:
        level, decision = "yellow", "verify_renewal_date"
    elif unread:
        level, decision = "yellow", "verify_exclusions_read"
    elif no_inventory:
        level, decision = "yellow", "verify_inventory_backup"
    elif not _label(broker_role):
        level, decision = "yellow", "needs_named_broker"
    elif family_approved is not True:
        level, decision = "yellow", "needs_family_approval"
    else:
        level, decision = "green", "review_ready"
    return _result(
        level, decision, policies=rows, duplicates=duplicates,
        stop_now=stop, renewal_expired=expired,
        exclusions_unread=unread,
        inventory_unchecked=no_inventory,
        declared_premium_total=round(
            sum(r["declared_premium"] for r in rows), 2),
        checklist=[
            "family reads coverage and exclusions before "
            "signing, with no hidden fine print; the named "
            "broker or insurer explains the policy",
            "promised coverage that is not written in the "
            "policy stops here: do not sign on a verbal "
            "promise",
            "home inventory with photos is also kept outside "
            "the home, and claim documents are labels ready "
            "before they are needed",
            "nothing is contracted, claimed, bought, paid or "
            "sent here; policy numbers never enter this plan"],
        note="review checklist only; family approves and the "
             "named broker explains the policy")


def real_estate_purchase_sale_checklist_plan(
        properties, buyer_approved=False, professional_role="",
        today_label=""):
    """Real-estate purchase/sale checklist; buyer approves.

    Total cost is arithmetic on declared price plus taxes and
    fees. Debt or a missing document stops the purchase; the
    named lawyer/broker checks documents at the registry.
    Nothing is bought, sold, signed or paid here.
    """
    refused = _guard(properties, professional_role,
                     today_label)
    if refused:
        return refused
    if not isinstance(properties, (list, tuple)) \
            or not properties:
        return _result("yellow", "verify",
                       detail="list property labels")
    rows, duplicates, seen = [], [], set()
    for prop in properties:
        if not isinstance(prop, dict):
            return _result("yellow", "verify",
                           detail="each property is an object")
        label = prop.get("property_label")
        category = prop.get("category", "buy")
        price = _num(prop.get("declared_price", 0))
        fees = _num(prop.get("declared_taxes_fees", 0))
        debt = _num(prop.get("declared_debt_amount", 0))
        documents = prop.get("documents_checked", False)
        missing = prop.get("document_missing", False)
        visit = prop.get("visit_notes_label", "")
        if not _label(label) or category not in (
                "buy", "sell", "rent") or any(
                    value is None or value < 0 for value in (
                        price, fees, debt)) or \
                not isinstance(documents, bool) or \
                not isinstance(missing, bool) or \
                (visit and not _label(visit)):
            return _result(
                "yellow", "verify_property",
                detail="property/visit labels only (never a "
                       "full address or document number), "
                       "known category, true/false checks and "
                       "non-negative declared numbers")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "property_label": clean, "category": category,
            "declared_price": price,
            "declared_taxes_fees": fees,
            "declared_total_cost": round(price + fees, 2),
            "declared_debt_amount": debt,
            "documents_checked": documents,
            "document_missing": missing,
            "visit_notes_label": visit.strip()[:80]
            if visit else ""})
    stop = [r["property_label"] for r in rows
            if r["declared_debt_amount"] > 0
            or r["document_missing"]]
    unchecked = [r["property_label"] for r in rows
                 if not r["documents_checked"]]
    if stop:
        level, decision = "red", "stop_debt_or_missing_document"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_property"
    elif unchecked:
        level, decision = "yellow", "verify_documents"
    elif not _label(professional_role):
        level, decision = "yellow", "needs_named_professional"
    elif buyer_approved is not True:
        level, decision = "yellow", "needs_buyer_approval"
    else:
        level, decision = "green", "checklist_ready"
    return _result(
        level, decision, properties=rows,
        duplicates=duplicates, stop_now=stop,
        documents_unchecked=unchecked,
        checklist=[
            "total cost adds declared price, taxes and fees "
            "beyond the advertised price; visits are recorded "
            "with the same comparison criteria and no hurry "
            "to close",
            "debt or a missing document stops the purchase "
            "here until the named lawyer or broker checks it "
            "at the registry",
            "documents are checked item by item before any "
            "signature, and the buyer decides with the "
            "professional's explanation",
            "nothing is bought, sold, rented, signed, paid or "
            "sent here; full addresses and document numbers "
            "never enter this plan"],
        note="checklist only; buyer approves and the named "
             "professional checks documents")


def small_team_hr_schedule_records_plan(
        records, manager_approved=False, accountant_role=""):
    """Small-team HR schedule/records checklist (labels only).

    Admission, vacation coverage and declared hours are checked
    against what was agreed; an hours record that does not
    match stops the plan. The named accountant checks
    obligations; nobody is monitored, hired, fired or paid here.
    """
    refused = _guard(records, accountant_role)
    if refused:
        return refused
    if not isinstance(records, (list, tuple)) or not records:
        return _result("yellow", "verify",
                       detail="list record labels")
    rows, duplicates, seen = [], [], set()
    for record in records:
        if not isinstance(record, dict):
            return _result("yellow", "verify",
                           detail="each record is an object")
        label = record.get("record_label")
        category = record.get("category", "hours")
        declared = _num(record.get("declared_hours", 0))
        agreed = _num(record.get("agreed_hours", 0))
        admission = record.get(
            "admission_checklist_checked", False)
        coverage = record.get("coverage_checked", False)
        shown = record.get("shown_to_employee", False)
        if not _label(label) or category not in (
                "admission", "vacation", "day_off",
                "overtime", "hours") or any(
                    value is None or value < 0 for value in (
                        declared, agreed)) or \
                not isinstance(admission, bool) or \
                not isinstance(coverage, bool) or \
                not isinstance(shown, bool):
            return _result(
                "yellow", "verify_record",
                detail="record label only (role, never an "
                       "employee name or document), known "
                       "category, true/false checks and "
                       "non-negative declared hours")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "record_label": clean, "category": category,
            "declared_hours": declared,
            "agreed_hours": agreed,
            "declared_hours_difference": round(
                declared - agreed, 2),
            "admission_checklist_checked": admission,
            "coverage_checked": coverage,
            "shown_to_employee": shown})
    stop = [r["record_label"] for r in rows
            if r["category"] in ("hours", "overtime")
            and r["agreed_hours"]
            and r["declared_hours"] != r["agreed_hours"]]
    admission_open = [r["record_label"] for r in rows
                      if r["category"] == "admission"
                      and not r["admission_checklist_checked"]]
    uncovered = [r["record_label"] for r in rows
                 if r["category"] in ("vacation", "day_off")
                 and not r["coverage_checked"]]
    unshown = [r["record_label"] for r in rows
               if r["category"] == "overtime"
               and not r["shown_to_employee"]]
    if stop:
        level, decision = "red", "stop_hours_mismatch"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_record"
    elif admission_open:
        level, decision = "yellow", "verify_admission_checklist"
    elif uncovered:
        level, decision = "yellow", "verify_team_coverage"
    elif unshown:
        level, decision = "yellow", "verify_shown_to_employee"
    elif not _label(accountant_role):
        level, decision = "yellow", "needs_named_accountant"
    elif manager_approved is not True:
        level, decision = "yellow", "needs_manager_approval"
    else:
        level, decision = "green", "records_ready"
    return _result(
        level, decision, records=rows, duplicates=duplicates,
        stop_now=stop, admission_unchecked=admission_open,
        coverage_unchecked=uncovered, overtime_unshown=unshown,
        checklist=[
            "admission is checked item by item and vacations "
            "are planned without leaving the team uncovered",
            "an hours record that does not match what was "
            "agreed stops here until manager and employee "
            "review it together; overtime is recorded and "
            "shown to the employee",
            "the named accountant checks obligations; labels "
            "are roles only, never employee names, documents "
            "or monitoring",
            "nobody is hired, fired, scheduled, paid or "
            "messaged here; the manager approves the roster"],
        note="records checklist only; manager approves and "
             "the named accountant checks obligations")


def photography_video_design_job_checklist_plan(
        jobs, creator_approved=False, client_approved=False):
    """Freelance photography/video/design job checklist.

    Equipment, recorded image consent and two-place backup are
    checked before delivery. Missing consent stops the shoot;
    clearing a card before two backups stops here. Nothing is
    published, deleted or sent here.
    """
    refused = _guard(jobs)
    if refused:
        return refused
    if not isinstance(jobs, (list, tuple)) or not jobs:
        return _result("yellow", "verify",
                       detail="list job labels")
    rows, duplicates, seen = [], [], set()
    for job in jobs:
        if not isinstance(job, dict):
            return _result("yellow", "verify",
                           detail="each job is an object")
        label = job.get("job_label")
        category = job.get("category", "photo")
        equipment = job.get("equipment_checked", False)
        consent = job.get("image_consent_recorded", False)
        contract = job.get("contract_label", "")
        backups = _num(job.get("declared_backup_places", 0))
        cleared = job.get("card_cleared", False)
        if not _label(label) or category not in (
                "photo", "video", "design") or \
                not isinstance(equipment, bool) or \
                not isinstance(consent, bool) or \
                (contract and not _label(contract)) or \
                backups is None or backups < 0 or \
                not isinstance(cleared, bool):
            return _result(
                "yellow", "verify_job",
                detail="job/contract labels only (never a "
                       "client name or contact), known "
                       "category, true/false checks and "
                       "non-negative declared backup places")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({
            "job_label": clean, "category": category,
            "equipment_checked": equipment,
            "image_consent_recorded": consent,
            "contract_label": contract.strip()[:80]
            if contract else "",
            "declared_backup_places": backups,
            "card_cleared": cleared})
    no_consent = [r["job_label"] for r in rows
                  if r["category"] in ("photo", "video")
                  and not r["image_consent_recorded"]]
    cleared_early = [r["job_label"] for r in rows
                     if r["card_cleared"]
                     and r["declared_backup_places"] < 2]
    unchecked = [r["job_label"] for r in rows
                 if not r["equipment_checked"]]
    backup_open = [r["job_label"] for r in rows
                   if r["declared_backup_places"] < 2]
    no_contract = [r["job_label"] for r in rows
                   if not r["contract_label"]]
    if no_consent:
        level, decision = "red", "stop_no_image_consent"
    elif cleared_early:
        level, decision = "red", "stop_card_cleared_early"
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_job"
    elif unchecked:
        level, decision = "yellow", "verify_equipment"
    elif backup_open:
        level, decision = "yellow", "verify_two_place_backup"
    elif no_contract:
        level, decision = "yellow", "verify_contract_label"
    elif creator_approved is not True:
        level, decision = "yellow", "needs_creator_approval"
    elif client_approved is not True:
        level, decision = "yellow", "needs_client_approval"
    else:
        level, decision = "green", "job_ready"
    return _result(
        level, decision, jobs=rows, duplicates=duplicates,
        stop_now=no_consent + cleared_early,
        equipment_unchecked=unchecked,
        backup_unchecked=backup_open,
        contract_missing=no_contract,
        checklist=[
            "equipment is checked before leaving and the "
            "contract and delivery are approved by creator "
            "and client",
            "missing image consent stops the shoot here: an "
            "image is only used with recorded consent from "
            "who will be photographed or filmed",
            "client files are backed up in two places before "
            "any card is cleared; clearing early stops here",
            "nothing is published, delivered, deleted or sent "
            "here; client names and contacts never enter "
            "this plan"],
        note="job checklist only; creator and client approve "
             "contract and delivery")




def _specific_area_plan(area_label, items, categories, checklist,
                        red_decision, approved=False,
                        responsible_role=""):
    """Shared safe core for batch H-K specific area functions."""
    refused = _guard(items, responsible_role)
    if refused:
        return refused
    # Risk language (mental-health area) stops without echoing it.
    texts = []
    _strings(items, texts)
    if any(_RISK_RE.search(t) for t in texts):
        return _result(
            "red", "stop_seek_help_now", area=area_label,
            detail="risk language: stop and seek professional or "
                   "emergency help now; text is never echoed",
            checklist=list(checklist))
    if not isinstance(items, (list, tuple)) or not items:
        return _result("yellow", "verify", area=area_label,
                       detail="list item labels")
    rows, duplicates, seen = [], [], set()
    for item in items:
        if not isinstance(item, dict):
            return _result("yellow", "verify", area=area_label,
                           detail="each item is an object")
        label = item.get("item_label")
        category = item.get("category", categories[0])
        checked = item.get("checked", False)
        red_flag = item.get("red_flag", False)
        quantity = _num(item.get("declared_quantity", 1))
        if not _label(label) or category not in categories or \
                not isinstance(checked, bool) or \
                not isinstance(red_flag, bool) or \
                quantity is None or quantity < 0:
            return _result(
                "yellow", "verify_item", area=area_label,
                detail="item label only (no contact/document), "
                       "known category, true/false checks and "
                       "non-negative declared quantity")
        clean = label.strip()[:80]
        if clean.lower() in seen:
            duplicates.append(clean)
        seen.add(clean.lower())
        rows.append({"item_label": clean, "category": category,
                     "checked": checked, "red_flag": red_flag,
                     "declared_quantity": quantity})
    stop = [r["item_label"] for r in rows if r["red_flag"]]
    unchecked = [r["item_label"] for r in rows if not r["checked"]]
    if stop:
        level, decision = "red", red_decision
    elif duplicates:
        level, decision = "yellow", "verify_duplicate_item"
    elif unchecked:
        level, decision = "yellow", "verify_checks"
    elif not _label(responsible_role):
        level, decision = "yellow", "needs_named_responsible"
    elif approved is not True:
        level, decision = "yellow", "needs_approval"
    else:
        level, decision = "green", "plan_ready"
    return _result(
        level, decision, area=area_label, items=rows,
        duplicates=duplicates, stop_now=stop,
        unchecked=unchecked,
        declared_quantity_total=round(
            sum(r["declared_quantity"] for r in rows), 2),
        checklist=list(checklist),
        note="plan/checklist only; named responsible person "
             "decides and nothing executes, sends, spends, "
             "deletes, moves a robot or tracks a person")



def beekeeping_pollinators_agroforestry_plan(items, approved=False, responsible_role=""):
    """Apicultura, polinizadores e agrofloresta: specific tested plan/checklist function."""
    return _specific_area_plan('Apicultura, polinizadores e agrofloresta', items, ['hive_observation', 'flowering', 'protection', 'agroforestry'], ['visit only with complete protective clothing and named beekeeper', 'flowering recorded without harvesting excess honey', 'neighbours warned before opening a hive; allergic person nearby stops the visit', 'nothing sprayed, harvested, bought or sold here'], 'stop_agitated_swarm_or_allergy', approved=approved, responsible_role=responsible_role)


def preventive_veterinary_wellbeing_plan(items, approved=False, responsible_role=""):
    """Veterinária preventiva e bem-estar animal: specific tested plan/checklist function."""
    return _specific_area_plan('Veterinária preventiva e bem-estar animal', items, ['vaccine_calendar', 'weight_feed_log', 'transport', 'wellbeing'], ['calendar only what the named veterinarian directed', 'weight recorded without changing food or dose here', 'ventilated secure transport planned; sick/injured animal stops for veterinarian', 'no diagnosis, medicine, dose or treatment here'], 'stop_sick_or_injured_animal', approved=approved, responsible_role=responsible_role)


def extreme_environment_robots_simulation_plan(items, approved=False, responsible_role=""):
    """Robôs subaquáticos, espaciais e ambientes extremos: specific tested plan/checklist function."""
    return _specific_area_plan('Robôs subaquáticos, espaciais e ambientes extremos', items, ['underwater_simulation', 'space_simulation', 'confined_simulation', 'communications'], ['mission simulated only; no real robot, rover, ROV or spacecraft commanded', 'loss of communication means stop in the plan', 'named environment specialist and rescue/communication plan required', 'no launch, entry, recovery or real vehicle operation here'], 'stop_no_rescue_or_communications', approved=approved, responsible_role=responsible_role)


def smart_cities_open_data_plan(items, approved=False, responsible_role=""):
    """Cidades inteligentes e dados abertos: specific tested plan/checklist function."""
    return _specific_area_plan('Cidades inteligentes e dados abertos', items, ['urban_report', 'protocol', 'open_data_indicator', 'neighbourhood_comparison'], ['report without exposing resident personal data', 'municipal protocol label followed until agency answers', 'open-data comparison cites source and date', 'nothing sent, published or used to identify a person here'], 'stop_data_could_identify_person', approved=approved, responsible_role=responsible_role)



def faith_community_neutral_logistics_plan(items, approved=False, responsible_role=""):
    """Comunidades de fé: logística neutra: specific tested plan/checklist function."""
    return _specific_area_plan('Comunidades de fé: logística neutra', items, ['volunteer_roster', 'room_booking', 'opening', 'cleaning'], ['roster without overloading the same volunteer', 'room booked without time conflict or unsafe capacity', 'neutral logistics only; nobody belief is recorded', 'nothing sent, charged or published here'], 'stop_room_over_safe_capacity', approved=approved, responsible_role=responsible_role)


def bus_van_charter_transport_plan(items, approved=False, responsible_role=""):
    """Transporte: ônibus, van e fretamento: specific tested plan/checklist function."""
    return _specific_area_plan('Transporte: ônibus, van e fretamento', items, ['route', 'visual_inspection', 'passenger_list', 'mileage_log'], ['tyres, lights and belts checked visually by named driver', 'passenger list labels checked at departure; licensed driver named', 'brake, tyre or steering defect stops the trip', 'nothing drives, navigates, tracks, books or pays here'], 'stop_vehicle_safety_defect', approved=approved, responsible_role=responsible_role)


def mental_health_routine_support_plan(items, approved=False, responsible_role=""):
    """Saúde mental: rotina e rede de apoio: specific tested plan/checklist function."""
    return _specific_area_plan('Saúde mental: rotina e rede de apoio', items, ['sleep_routine', 'daily_tasks', 'support_network', 'calm_pause'], ['light routine in the person own words, without diagnosis or treatment', 'task overload flagged to reduce, never as punishment', 'named support/professional for when help is needed; risk stops for help now', 'nothing recorded, tracked, sent or judged here'], 'stop_seek_help_now', approved=approved, responsible_role=responsible_role)


def animal_shelter_adoption_care_plan(items, approved=False, responsible_role=""):
    """Animais: abrigo, adoção e cuidados: specific tested plan/checklist function."""
    return _specific_area_plan('Animais: abrigo, adoção e cuidados', items, ['feeding_routine', 'vaccine_due', 'adoption_check', 'kennel_care'], ['responsible adoption with visit and term recorded as labels', 'vaccines only with named veterinarian', 'food and water checked per kennel; unsafe home stops adoption', 'no animal sold, medicated, treated or transported here'], 'stop_unsafe_adoption_home', approved=approved, responsible_role=responsible_role)



def home_gardening_compost_plan(items, approved=False, responsible_role=""):
    """Jardinagem, hortas e compostagem doméstica: specific tested plan/checklist function."""
    return _specific_area_plan('Jardinagem, hortas e compostagem doméstica', items, ['balcony_garden', 'compost', 'watering', 'harvest_log'], ['compost balanced with dry material and no persistent odour', 'watering by declared soil moisture without flooding', 'harvest recorded by date label', 'no pesticide, fertilizer dose or plant-disease diagnosis here'], 'stop_pests_or_strong_odour', approved=approved, responsible_role=responsible_role)


def home_water_tank_leak_plan(items, approved=False, responsible_role=""):
    """Água em casa: caixa, vazamentos e economia: specific tested plan/checklist function."""
    return _specific_area_plan('Água em casa: caixa, vazamentos e economia', items, ['tank_cleaning', 'visible_leak', 'bill_log', 'saving_plan'], ['bill increase only flags a possible leak; plumber confirms', 'tank cleaning only with named responsible person and safety', 'contaminated water or missing tank lid stops the plan', 'no plumbing, tank entry, chemical or repair work here'], 'stop_contaminated_water_or_no_lid', approved=approved, responsible_role=responsible_role)


def exam_language_study_plan(items, approved=False, responsible_role=""):
    """Estudos: concursos, idiomas e reforço: specific tested plan/checklist function."""
    return _specific_area_plan('Estudos: concursos, idiomas e reforço', items, ['exam_plan', 'language_practice', 'review', 'registration_deadline'], ['study plan divided by subject from the official notice', 'errors reviewed before new material', 'registration deadline remembered before it closes', 'nothing submitted, paid, cheated or guaranteed here'], 'stop_official_notice_changed', approved=approved, responsible_role=responsible_role)


def civil_drone_inspection_mapping_plan(items, approved=False, responsible_role=""):
    """Drones civis: inspeção e mapeamento autorizado: specific tested plan/checklist function."""
    return _specific_area_plan('Drones civis: inspeção e mapeamento autorizado', items, ['inspection_simulation', 'authorization', 'operator', 'image_privacy'], ['inspection planned/simulated only; licensed operator owns any real flight', 'people below, strong wind or missing authorization cancels the plan', 'images never expose home/person without permission', 'no drone flown, tracked, recorded or commanded here'], 'stop_no_authorization_or_people_below', approved=approved, responsible_role=responsible_role)



def city_upkeep_parks_lighting_plan(items, approved=False, responsible_role=""):
    """Cidades: zeladoria, praças e iluminação: specific tested plan/checklist function."""
    return _specific_area_plan('Cidades: zeladoria, praças e iluminação', items, ['park_upkeep', 'tree_pruning', 'street_light', 'protocol'], ['pruning recorded with place label and responsible team', 'lamp replacement only by city team', 'fallen wire or tree about to fall isolates area and stops plan', 'nothing sent, repaired, climbed or paid here'], 'stop_fallen_wire_or_tree', approved=approved, responsible_role=responsible_role)


def university_lab_library_plan(items, approved=False, responsible_role=""):
    """Universidades: laboratórios e bibliotecas: specific tested plan/checklist function."""
    return _specific_area_plan('Universidades: laboratórios e bibliotecas', items, ['lab_inventory', 'calibration', 'library_collection', 'periodicals'], ['expired reagent separated for technical disposal by named lab lead', 'calibration only with named technician', 'collection organized without discarding without decision', 'leaking/unlabelled reagent stops plan; nothing handled here'], 'stop_leaking_or_unlabelled_reagent', approved=approved, responsible_role=responsible_role)


def bereavement_inventory_family_plan(items, approved=False, responsible_role=""):
    """Luto, inventário e organização familiar planejada: specific tested plan/checklist function."""
    return _specific_area_plan('Luto, inventário e organização familiar planejada', items, ['family_documents', 'funeral_expenses', 'inventory_labels', 'heir_labels'], ['documents organized calmly without exposing the family', 'expenses recorded with receipt labels', 'inventory only with named lawyer/notary guidance', 'no signature, legal advice, payment or document number here'], 'stop_no_legal_guidance_for_signature', approved=approved, responsible_role=responsible_role)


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
    checks.append(public_services_citizenship_deadline_plan(
        [{"item_label": "renovar documento",
          "agency_label": "orgao oficial",
          "official_source_label": "official:gov",
          "due_label": "2027-01-20"}],
        citizen_approved=True,
        today_label="2026-12-31")["level"] == "green")
    checks.append(environment_home_habits_observation_plan(
        [{"entry_label": "reciclavel", "category": "recycling",
          "declared_quantity": 2, "unit": "kg"}],
        owner_approved=True)["level"] == "green")
    checks.append(
        sport_leisure_tourism_activity_checklist_plan(
            [{"activity_label": "caminhada",
              "category": "hike", "duration_minutes": 60,
              "water_checked": True, "route_checked": True}],
            participant_approved=True)["level"] == "green")
    checks.append(culture_media_creation_rights_draft_plan(
        [{"project_label": "curta", "category": "script",
          "rights_status": "own_work"}],
        creator_approved=True)["level"] == "green")
    checks.append(world_contexts_local_adaptation_plan(
        [{"place_label": "rota seca", "season": "dry_season",
          "local_risk": "desert_heat",
          "official_source_label": "official:local",
          "water_shade_rest_checked": True}],
        guide_approved=True,
        guide_role="guia local")["level"] == "green")
    checks.append(pregnancy_baby_care_reminder_log_plan(
        [{"entry_label": "consulta pre-natal",
          "category": "prenatal_appointment",
          "date_label": "2027-01-20"}],
        family_approved=True,
        professional_role="obstetra")["level"] == "green")
    checks.append(rehabilitation_prescribed_exercise_log_plan(
        [{"exercise_label": "exercicio prescrito",
          "prescribed_by_professional": True,
          "pain_before": 3, "pain_after": 3,
          "support_checked": True}],
        therapist_approved=True,
        therapist_role="fisioterapeuta")["level"] == "green")
    checks.append(worker_ergonomics_workstation_check_plan(
        [{"station_label": "posto 1",
          "chair_screen_keyboard_checked": True,
          "feet_support_checked": True,
          "break_recorded": True}],
        employer_approved=True,
        professional_role="saude do trabalho")["level"]
        == "green")
    checks.append(food_industry_batch_quality_log_plan(
        [{"batch_label": "lote 1",
          "ingredient_label": "ingrediente a",
          "chamber_temperature_c": 4, "declared_min_c": 2,
          "declared_max_c": 6, "hygiene_checked": True,
          "water_refrigeration_checked": True,
          "expiry_label": "2027-01-20"}],
        technician_approved=True,
        technician_role="responsavel tecnico",
        today_label="2026-12-31")["level"] == "green")
    checks.append(textile_garment_cutting_waste_plan(
        [{"fabric_label": "tecido a",
          "composition_label": "algodao",
          "meters_available": 10, "pieces": 4,
          "meters_per_piece": 2,
          "leftover_reuse_label": "retalho para bolso",
          "pattern_matches_fabric": True,
          "sewing_checked": True}],
        workshop_approved=True)["level"] == "green")
    checks.append(solar_battery_generation_observation_plan(
        [{"system_label": "sistema 1",
          "monthly_consumption_kwh": 300,
          "monthly_generation_kwh": 240,
          "battery_percent": 80,
          "visual_inspection_checked": True}],
        installer_approved=True,
        installer_role="instalador")["level"] == "green")
    checks.append(municipal_sanitation_report_draft_plan(
        [{"report_label": "vazamento esquina",
          "category": "street_leak",
          "street_reference_label": "rua a esquina rua b",
          "agency_label": "orgao de saneamento"}],
        resident_approved=True)["level"] == "green")

    checks.append(ports_airports_terminal_trip_checklist_plan(
        [{"trip_label": "voo manha",
          "terminal_type": "airport",
          "document_label": "documento com foto",
          "document_expiry_label": "2028-01-20",
          "name_matches_ticket": True,
          "accessibility_checked": True,
          "arrival_time_label": "08:00"}],
        traveler_approved=True,
        today_label="2026-12-31")["level"] == "green")
    checks.append(rail_metro_urban_route_plan(
        [{"leg_label": "metro centro", "mode": "metro",
          "official_source_label": "official:metro",
          "transfer_buffer_minutes": 10,
          "crowding": "normal",
          "alternative_label": "onibus avenida"}],
        passenger_approved=True)["level"] == "green")
    checks.append(telecom_local_network_observation_plan(
        [{"entry_label": "internet casa",
          "declared_plan_mbps": 300,
          "declared_measured_mbps": 270,
          "declared_devices": 6,
          "vault_checked": True}],
        owner_approved=True)["level"] == "green")
    checks.append(
        cooperative_assembly_minutes_cost_share_plan(
            [{"item_label": "rateio telhado",
              "category": "cost_share",
              "declared_total_cost": 1200,
              "declared_members": 12}],
            assembly_approved=True)["level"] == "green")
    checks.append(insurance_family_protection_policy_review_plan(
        [{"policy_label": "seguro casa", "category": "home",
          "coverage_label": "incendio e roubo",
          "exclusions_read": True,
          "inventory_photo_checked": True,
          "inventory_offsite_checked": True,
          "declared_premium": 120,
          "renewal_label": "2027-01-20"}],
        family_approved=True, broker_role="corretor",
        today_label="2026-12-31")["level"] == "green")
    checks.append(real_estate_purchase_sale_checklist_plan(
        [{"property_label": "casa bairro a",
          "category": "buy", "declared_price": 300000,
          "declared_taxes_fees": 15000,
          "documents_checked": True,
          "visit_notes_label": "visita registrada"}],
        buyer_approved=True,
        professional_role="advogado")["level"] == "green")
    checks.append(small_team_hr_schedule_records_plan(
        [{"record_label": "equipe vendas",
          "category": "vacation", "coverage_checked": True}],
        manager_approved=True,
        accountant_role="contador")["level"] == "green")
    checks.append(photography_video_design_job_checklist_plan(
        [{"job_label": "ensaio familia", "category": "photo",
          "equipment_checked": True,
          "image_consent_recorded": True,
          "contract_label": "contrato assinado",
          "declared_backup_places": 2}],
        creator_approved=True,
        client_approved=True)["level"] == "green")
    checks.append(beekeeping_pollinators_agroforestry_plan([{"item_label": "item exemplo", "category": 'hive_observation', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(preventive_veterinary_wellbeing_plan([{"item_label": "item exemplo", "category": 'vaccine_calendar', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(extreme_environment_robots_simulation_plan([{"item_label": "item exemplo", "category": 'underwater_simulation', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(smart_cities_open_data_plan([{"item_label": "item exemplo", "category": 'urban_report', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(faith_community_neutral_logistics_plan([{"item_label": "item exemplo", "category": 'volunteer_roster', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(bus_van_charter_transport_plan([{"item_label": "item exemplo", "category": 'route', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(mental_health_routine_support_plan([{"item_label": "item exemplo", "category": 'sleep_routine', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(animal_shelter_adoption_care_plan([{"item_label": "item exemplo", "category": 'feeding_routine', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(home_gardening_compost_plan([{"item_label": "item exemplo", "category": 'balcony_garden', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(home_water_tank_leak_plan([{"item_label": "item exemplo", "category": 'tank_cleaning', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(exam_language_study_plan([{"item_label": "item exemplo", "category": 'exam_plan', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(civil_drone_inspection_mapping_plan([{"item_label": "item exemplo", "category": 'inspection_simulation', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(city_upkeep_parks_lighting_plan([{"item_label": "item exemplo", "category": 'park_upkeep', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(university_lab_library_plan([{"item_label": "item exemplo", "category": 'lab_inventory', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    checks.append(bereavement_inventory_family_plan([{"item_label": "item exemplo", "category": 'family_documents', "checked": True}], approved=True, responsible_role="responsavel nomeado")["level"] == "green")
    return {"ok": all(checks), "checks": len(checks),
            "passed": sum(checks), **_BASE}
