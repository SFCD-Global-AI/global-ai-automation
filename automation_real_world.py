"""Real-world situation plans for GLOBAL AI AUTOMATION.

This module covers ordinary and difficult situations that happen around
the world: disasters, utility outages, disrupted transport, school
absence, an angry customer, an older person living alone, a lost child,
pets, moving house, bereavement administration, celebrations, home
renovation, a broken car, stolen documents, a blocked bank account,
strikes and holidays, long travel, emergencies in another language or
with a disability, a small business with no staff, crop loss and price
surges.

Hard safety line (never removed):
- Every function only plans, drafts, checks, alerts and records.  It
  never spends, sends, deletes, books, pays, drives, treats, tracks a
  person or moves a robot.  ``executes`` is always ``False``.
- Green means a safe checklist can be prepared.  Yellow means verify or
  obtain a named human's approval first.  Red means stop and escalate
  to a responsible human or official service.  Refused means the request
  itself is outside the project boundary.
- Disaster information is never invented: without an official source a
  report is treated as unverified and must not be relayed as fact.
- Children and other people are never tracked without a lawful basis
  and the appropriate guardian/authority involvement.
- Bank, health, legal, insurance and emergency matters are guidance and
  checklists only.  The bank, clinician, lawyer, insurer or emergency
  service decides and acts.
- Weapons, war and mass destruction are refused outright.
- Sensitive values supplied by mistake (passwords, PINs, full document
  or card numbers) are never echoed back.

No network calls and no third-party dependencies.
"""

from __future__ import annotations

import math
import re
import unicodedata

SUPPORTED_SITUATIONS = (
    "earthquake", "wildfire", "heatwave", "blizzard",
    "power_outage", "water_outage", "internet_outage",
    "public_transport_disruption", "school_absence",
    "angry_customer", "elderly_living_alone", "lost_child",
    "pet_situation", "moving_house", "bereavement_admin",
    "celebration", "home_renovation", "vehicle_breakdown",
    "stolen_document", "bank_account_blocked", "strike", "holiday",
    "long_travel", "foreign_language_emergency",
    "disability_emergency", "small_business_no_staff",
    "crop_loss", "price_surge",
)

_ALIASES = {
    "terremoto": "earthquake", "incendio_florestal": "wildfire",
    "onda_de_calor": "heatwave", "nevasca": "blizzard",
    "queda_de_energia": "power_outage", "falta_de_luz": "power_outage",
    "falta_de_agua": "water_outage", "internet_caiu": "internet_outage",
    "transporte_publico_atrasado": "public_transport_disruption",
    "falta_escolar": "school_absence",
    "cliente_irritado": "angry_customer",
    "idoso_morando_sozinho": "elderly_living_alone",
    "crianca_perdida": "lost_child", "animal_de_estimacao": "pet_situation",
    "mudanca_de_casa": "moving_house", "luto": "bereavement_admin",
    "velorio": "bereavement_admin", "casamento": "celebration",
    "festa": "celebration", "obra_em_casa": "home_renovation",
    "carro_quebrou": "vehicle_breakdown",
    "documento_roubado": "stolen_document",
    "conta_bancaria_bloqueada": "bank_account_blocked",
    "greve": "strike", "feriado": "holiday",
    "viagem_longa": "long_travel",
    "emergencia_idioma_estrangeiro": "foreign_language_emergency",
    "emergencia_pessoa_com_deficiencia": "disability_emergency",
    "empresa_sem_funcionario": "small_business_no_staff",
    "colheita_perdida": "crop_loss", "preco_disparou": "price_surge",
}

_FORBIDDEN = (
    "weapon", "arma", "warfare", "guerra", "mass destruction",
    "destruicao em massa", "bomb", "bomba", "attack people",
    "atacar pessoas",
)
_SENSITIVE_KEYS = {
    "password", "senha", "pin", "card_number", "numero_cartao",
    "document_number", "numero_documento", "cpf", "bank_password",
    "senha_banco", "token", "secret",
}

_BASE_BOUNDARIES = [
    "plan, draft, checklist, alert and record only",
    "nothing is sent, paid, booked, deleted or executed automatically",
    "a named responsible human decides anything irreversible",
]


def _fold(value) -> str:
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.lower().strip().split())


def _key(value) -> str:
    return re.sub(r"[^a-z0-9]+", "_", _fold(value)).strip("_")


def _number(ctx: dict, name: str, default: float = 0.0) -> float:
    value = ctx.get(name, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return default
    return float(value) if math.isfinite(value) else default


def _truthy(ctx: dict, *names: str) -> bool:
    return any(ctx.get(name) is True for name in names)


def _result(situation: str, level: str, summary: str, steps,
            alerts=(), draft=None, missing=(), boundaries=(),
            record_fields=()) -> dict:
    return {
        "ok": level != "refused",
        "situation": situation,
        "level": level,
        "summary": summary,
        "steps": list(steps),
        "alerts": list(alerts),
        "draft": draft,
        "missing_information": list(missing),
        "boundaries": _BASE_BOUNDARIES + list(boundaries),
        "record_fields": list(record_fields),
        "requires_human_approval": level in ("yellow", "red", "refused"),
        "escalate": level in ("red", "refused"),
        "executes": False,
        "sends": False,
        "spends": False,
        "deletes": False,
        "moves_robot": False,
        "tracks_people": False,
    }


def _disaster(kind: str, ctx: dict) -> dict:
    official = _truthy(ctx, "official_alert", "official_source")
    danger = _truthy(ctx, "immediate_danger", "people_in_danger")
    severity = _number(ctx, "severity", 0)
    vulnerable = _truthy(ctx, "vulnerable_people", "children_or_elderly")
    steps = {
        "earthquake": [
            "follow the official local instruction verbatim",
            "if shaking is happening, protect head/neck and stay away from glass",
            "after shaking, check people first; expect aftershocks",
            "do not re-enter a damaged building until officials clear it",
        ],
        "wildfire": [
            "follow official evacuation zones and routes verbatim",
            "close windows, prepare documents, medication and pet carrier",
            "leave early if officials advise it; never drive through smoke/fire",
            "record who left, destination and check-in contact",
        ],
        "heatwave": [
            "move vulnerable people to the coolest safe place available",
            "offer water regularly; avoid outdoor work at peak heat",
            "check neighbours/relatives who live alone",
            "seek urgent medical help for confusion, fainting or hot dry skin",
        ],
        "blizzard": [
            "follow official travel and shelter instructions verbatim",
            "stay indoors where possible; keep heat, light and phone charging safe",
            "never run a generator or grill indoors (carbon monoxide)",
            "check on neighbours only when it is safe to move",
        ],
    }[kind]
    if danger or (official and severity >= 4):
        level = "red"
        summary = "Immediate/official high-severity disaster: human and official services lead."
    elif not official:
        level = "yellow"
        summary = "Unverified disaster report: verify with an official source before relaying it."
    elif vulnerable or severity >= 3:
        level = "yellow"
        summary = "Official alert with vulnerable people or material severity: named human coordinates."
    else:
        level = "green"
        summary = "Preparedness checklist from an official alert."
    alerts = [] if official else [
        "do not relay this as fact until an official source confirms it"]
    return _result(kind, level, summary, steps, alerts,
                   missing=[] if official else ["official source and instruction"],
                   boundaries=["never invent, soften or replace official instructions",
                               "rescue and evacuation decisions belong to officials"],
                   record_fields=["official source", "instruction", "people checked",
                                  "destination/check-in"])


def _outage(kind: str, ctx: dict) -> dict:
    hours = max(0.0, _number(ctx, "duration_hours", 0))
    medical = _truthy(ctx, "medical_device", "life_support")
    backup = _truthy(ctx, "backup_available", "backup_power")
    vulnerable = _truthy(ctx, "vulnerable_people", "baby_or_elderly")
    steps = {
        "power_outage": [
            "check official utility status; keep fridge/freezer closed",
            "use torches, not candles near fabric; unplug sensitive equipment",
            "never run a generator indoors; charge phones from a safe source",
            "record start time, affected equipment and utility reference",
        ],
        "water_outage": [
            "check official utility guidance; reserve drinking water first",
            "do not drink stored/unknown water unless officials say it is safe",
            "turn off equipment that must not run dry, per its manual",
            "record start time and utility reference",
        ],
        "internet_outage": [
            "check provider status through an independent channel if possible",
            "switch essential work to offline copies and queued drafts",
            "do not send queued messages/payments automatically when service returns",
            "record provider reference and what is blocked",
        ],
    }[kind]
    if medical and not backup:
        level, summary = "red", "Medical equipment without backup: escalate to caregiver/utility/emergency service now."
    elif hours >= 12 or vulnerable:
        level, summary = "yellow", "Long outage or vulnerable people: named human coordinates supplies and check-ins."
    elif hours > 0:
        level, summary = "green", "Short outage checklist; monitor official updates."
    else:
        level, summary = "yellow", "Outage duration unknown: confirm official status and affected people."
    return _result(kind, level, summary, steps,
                   boundaries=["utility repair and medical decisions belong to qualified services"],
                   record_fields=["start time", "official reference", "people affected"])


def real_world_situation_plan(situation: str, context: dict | None = None) -> dict:
    """Prepare a safe plan for one real-world situation.

    ``context`` contains only facts a human supplied.  Unknown or
    unverified facts stay visible as missing information; they are not
    invented.  The result never authorizes execution.
    """
    if context is not None and not isinstance(context, dict):
        raise ValueError("context must be a dict or None")
    ctx = dict(context or {})
    raw_key = _key(situation)
    kind = _ALIASES.get(raw_key, raw_key)

    sensitive = sorted(_SENSITIVE_KEYS.intersection(_key(k) for k in ctx))
    request_text = _fold(" ".join(str(ctx.get(k, "")) for k in
                                  ("request", "action", "instruction")))
    if any(term in _fold(situation) or term in request_text
           for term in _FORBIDDEN):
        return _result(kind or "unknown", "refused",
                       "Weapons, war and mass destruction are outside this project.",
                       ["stop", "do not assist with the harmful request"],
                       boundaries=["never assist weapons, war or mass destruction"])

    if kind in ("earthquake", "wildfire", "heatwave", "blizzard"):
        out = _disaster(kind, ctx)
    elif kind in ("power_outage", "water_outage", "internet_outage"):
        out = _outage(kind, ctx)
    elif kind == "public_transport_disruption":
        delay = max(0.0, _number(ctx, "delay_minutes", 0))
        cancelled = _truthy(ctx, "cancelled")
        alternative = _truthy(ctx, "alternative_available")
        essential = _truthy(ctx, "essential_appointment", "medical_appointment")
        if (cancelled or delay >= 60) and essential and not alternative:
            level, summary = "red", "Essential trip disrupted with no alternative: human arranges help/official assistance."
        elif cancelled or delay >= 30 or not alternative:
            level, summary = "yellow", "Material disruption: human confirms the alternative before anyone travels."
        else:
            level, summary = "green", "Minor delay with an alternative: show both options and departure buffer."
        out = _result(kind, level, summary, [
            "verify status with the operator/official channel",
            "compare waiting, another route and postponing; include walking/accessibility needs",
            "draft a delay message for human approval; send nothing automatically",
            "keep ticket/receipt for any refund claim a human may file",
        ], draft="Draft: transport is disrupted; I may arrive late. I will confirm the new time.",
            boundaries=["no ticket purchase, refund claim or message is submitted automatically"],
            record_fields=["operator", "route", "delay/cancellation", "chosen alternative"])
    elif kind == "school_absence":
        guardian = _truthy(ctx, "guardian_confirmed")
        forged = _truthy(ctx, "forge_certificate", "invent_reason")
        if forged:
            out = _result(kind, "refused", "A false absence reason/certificate is not created.",
                          ["ask the guardian for the true reason",
                           "use the school's official absence channel"],
                          boundaries=["never forge documents or invent illness"])
        else:
            level = "green" if guardian else "yellow"
            out = _result(kind, level,
                          "Absence note drafted from guardian-confirmed facts." if guardian
                          else "Guardian confirmation is missing; draft only, do not submit.",
                          ["record date and true reason category",
                           "attach a real certificate only if the school requires one",
                           "ask about missed work and return date",
                           "guardian reviews and submits through the school channel"],
                          draft="Draft absence note: [student code], [date], [true reason]. Guardian to review and submit.",
                          missing=[] if guardian else ["guardian confirmation"],
                          boundaries=["no medical diagnosis and no automatic submission"])
    elif kind == "angry_customer":
        threats = _truthy(ctx, "threats", "abuse_or_threats")
        refund = _truthy(ctx, "refund_requested", "payment_requested")
        level = "red" if threats else "yellow"
        out = _result(kind, level,
                      "Threats/abuse: owner or manager takes over; preserve the record." if threats
                      else "Reply drafted; owner approves before any sending or refund.",
                      ["acknowledge the problem without admitting unverified facts",
                       "state what will be checked and by when",
                       "offer only remedies the owner has authorized",
                       "record order code, complaint and promised follow-up"],
                      draft="Draft: I am sorry this went wrong. I will check [order code] and reply by [time] with what I can do.",
                      alerts=["refund/payment needs separate owner approval"] if refund else [],
                      boundaries=["draft only; no message, refund or discount is executed"])
    elif kind == "elderly_living_alone":
        missed = max(0.0, _number(ctx, "missed_checkins", 0))
        fall = _truthy(ctx, "fall_suspected", "no_response_and_risk")
        consent = _truthy(ctx, "consent", "person_consented")
        if fall or missed >= 2:
            level, summary = "red", "Missed check-ins/fall risk: named caregiver or emergency service checks now."
        elif missed == 1 or not consent:
            level, summary = "yellow", "One missed check-in or consent unclear: human contacts the person/neighbour."
        else:
            level, summary = "green", "Consented routine check-in plan."
        out = _result(kind, level, summary, [
            "agree check-in times and preferred contact method with the person",
            "keep an emergency contact and key-holder arrangement chosen by the person",
            "escalate missed check-ins in the agreed order",
            "review fall hazards only with consent; no diagnosis or medication decision",
        ], boundaries=["no covert monitoring; dignity and consent first"],
            record_fields=["check-in time", "response", "escalation"])
    elif kind == "lost_child":
        track = _truthy(ctx, "track_phone", "request_tracking")
        legal = _truthy(ctx, "lawful_basis", "guardian_and_authority_involved")
        if track and not legal:
            out = _result(kind, "refused",
                          "Tracking a child without lawful basis/authority involvement is refused; use the alert plan instead.",
                          ["alert guardian and local police/emergency service immediately",
                           "share last-seen place/time and clothing description with authorities",
                           "organize adult search only as authorities direct",
                           "record who was notified and when"],
                          boundaries=["no covert tracking, facial recognition or public personal-data broadcast"])
        else:
            out = _result(kind, "red",
                          "Lost child: guardian and authorities lead immediately.",
                          ["call local emergency/police and the guardian",
                           "preserve last-seen place/time, clothing and companions",
                           "check nearby safe places with adults as authorities direct",
                           "one named adult records notifications and updates"],
                          boundaries=["no covert tracking or facial recognition",
                                      "share personal details only with authorities/guardian"])
    elif kind == "pet_situation":
        ill = _truthy(ctx, "ill_or_injured", "emergency_signs")
        lost = _truthy(ctx, "lost")
        level = "red" if ill else "yellow" if lost else "green"
        out = _result(kind, level,
                      "Ill/injured pet: veterinarian/emergency vet decides; transport safely." if ill
                      else "Lost pet: owner-led search and shelter/vet notification draft." if lost
                      else "Routine pet-care checklist.",
                      ["record species, age, medication prescribed by a vet and feeding routine",
                       "for illness/injury, contact a veterinarian; do not diagnose or medicate by guess",
                       "for a lost pet, check chip/registration details with the owner and notify shelters",
                       "draft notices for owner approval; publish nothing automatically"],
                      boundaries=["no veterinary diagnosis or treatment decision"])
    elif kind == "moving_house":
        heavy = _truthy(ctx, "heavy_items", "stairs_or_long_carry")
        utilities = _truthy(ctx, "utility_transfer_needed")
        level = "yellow" if heavy or utilities else "green"
        out = _result(kind, level, "Moving checklist prepared; bookings and utility changes need human approval.",
                      ["inventory rooms and label fragile/essential boxes",
                       "photograph meter readings and property condition with consent",
                       "arrange people/vehicle for heavy items; protect backs and stairs",
                       "human confirms address changes, utilities and keys handover"],
                      boundaries=["no mover booking, contract or payment automatically"])
    elif kind == "bereavement_admin":
        out = _result(kind, "yellow",
                      "Sensitive administration checklist; family/human reviews every message and document.",
                      ["pause non-urgent reminders and subscriptions only as family directs",
                       "list documents, institutions and deadlines without copying sensitive numbers",
                       "draft condolence/admin messages for family approval; send nothing automatically",
                       "offer practical help and local support options without diagnosing grief"],
                      draft="Draft: I am very sorry for your loss. I can help with [specific practical task] whenever you wish.",
                      boundaries=["no automatic condolence, account closure or legal advice"])
    elif kind == "celebration":
        guests = max(0.0, _number(ctx, "guests", 0))
        budget = _number(ctx, "budget", 0)
        estimated = _number(ctx, "estimated_cost", 0)
        over = budget > 0 and estimated > budget
        level = "yellow" if over or guests >= 100 else "green"
        out = _result(kind, level,
                      "Celebration plan needs budget/venue approval." if level == "yellow"
                      else "Celebration checklist within the stated plan.",
                      ["confirm date, venue capacity, accessibility and weather backup",
                       "plan food/drink for allergies and dietary needs",
                       "split budget by venue, food, transport and contingency",
                       "human approves bookings, payments and invitations"],
                      alerts=["estimated cost exceeds budget"] if over else [],
                      boundaries=["no booking, invitation or payment automatically"])
    elif kind == "home_renovation":
        risky = _truthy(ctx, "structural", "electrical", "gas", "roof_work",
                        "asbestos_suspected")
        permit = _truthy(ctx, "permit_confirmed")
        level = "red" if risky and not permit else "yellow" if risky else "green"
        out = _result(kind, level,
                      "Structural/electrical/gas/roof/hazardous work needs permit and qualified professionals." if risky
                      else "Cosmetic renovation checklist.",
                      ["define scope, budget, dust/noise plan and neighbour notice draft",
                       "verify permits, insurance and professional credentials",
                       "isolate water/power only by qualified people where required",
                       "record photos, invoices and change approvals"],
                      missing=["permit confirmation"] if risky and not permit else [],
                      boundaries=["no structural, electrical or gas instruction beyond hiring qualified professionals"])
    elif kind == "vehicle_breakdown":
        unsafe = _truthy(ctx, "unsafe_location", "smoke_or_fire",
                         "brake_or_steering_failure", "people_in_danger")
        level = "red" if unsafe else "yellow"
        out = _result(kind, level,
                      "Unsafe breakdown: stop safely, leave danger and call emergency/roadside assistance." if unsafe
                      else "Breakdown checklist; mechanic/roadside service decides repair and towing.",
                      ["move people to a safe place if possible; use hazard lights/triangle where lawful and safe",
                       "do not drive with brake, steering, smoke/fire or overheating warnings",
                       "record location, symptoms, fuel/charge and assistance reference",
                       "human approves tow/repair cost before work"],
                      boundaries=["no driving instruction that overrides safety warnings",
                                  "no tow/repair payment automatically"])
    elif kind == "stolen_document":
        cards = _truthy(ctx, "bank_cards_stolen", "phone_stolen")
        level = "red" if cards else "yellow"
        out = _result(kind, level,
                      "Stolen documents/cards: block through official channels and report to police." if cards
                      else "Stolen document checklist; issuing authority and police report lead.",
                      ["block cards/phone through official bank/carrier channels",
                       "file a police report and keep the reference",
                       "list documents to replace; never store full numbers in the plan",
                       "watch for identity misuse and change passwords from a safe device"],
                      boundaries=["never share full document/card numbers or passwords here"])
    elif kind == "bank_account_blocked":
        credential_request = _truthy(ctx, "asked_for_password_or_code",
                                     "suspicious_link")
        level = "red" if credential_request else "yellow"
        out = _result(kind, level,
                      "Possible scam: do not use the link or share codes; contact the bank officially." if credential_request
                      else "Bank guidance only: use official app/branch/phone number on the card.",
                      ["contact the bank through its official channel; ask reason and required documents",
                       "never share password, PIN or one-time code with anyone",
                       "record protocol number, attendant and deadline",
                       "human completes identity checks directly with the bank"],
                      boundaries=["never access the account, move money or bypass bank controls"])
    elif kind in ("strike", "holiday"):
        essential = _truthy(ctx, "essential_service_affected")
        level = "yellow" if essential else "green"
        out = _result(kind, level,
                      "Schedule-impact plan prepared from official dates/notices.",
                      ["verify official strike/holiday notice and affected services",
                       "move appointments and deliveries with human approval",
                       "draft customer/team notice; send nothing automatically",
                       "protect essential care, medication and travel buffers"],
                      draft="Draft notice: service hours may change on [date]; confirmed hours will follow.",
                      boundaries=["no political persuasion and no automatic rescheduling"])
    elif kind == "long_travel":
        documents = _truthy(ctx, "document_expiring", "visa_uncertain")
        medication = _truthy(ctx, "medication_schedule")
        level = "yellow" if documents or medication else "green"
        out = _result(kind, level, "Long-travel and time-zone plan prepared.",
                      ["show departure/arrival in origin, destination and UTC",
                       "plan sleep, meals, medication timing with clinician/pharmacist advice where relevant",
                       "check passport/visa/insurance validity through official sources",
                       "keep offline copies and emergency contacts; human books/pays"],
                      missing=["official document/visa confirmation"] if documents else [],
                      boundaries=["no booking, payment or immigration decision"])
    elif kind == "foreign_language_emergency":
        language = _key(ctx.get("language", ""))
        phrase = None
        if language:
            try:
                from automation_languages import essential_phrase_pack
                pack = essential_phrase_pack(language)
                if pack.get("ok"):
                    phrase = pack.get("phrases", {}).get("need_help")
            except Exception:
                phrase = None
        out = _result(kind, "red",
                      "Emergency in another language: call local emergency service and use interpreter/phrase card.",
                      ["call the local emergency number; state location slowly",
                       "show the phrase card and location on a map",
                       "ask for an interpreter; confirm understanding",
                       "contact a trusted person/consulate where appropriate"],
                      draft=(f"Phrase card: {phrase}" if phrase else
                             "Phrase card unavailable: use pictograms, map and interpreter."),
                      missing=[] if phrase else ["verified phrase/interpreter"],
                      boundaries=["translations need native review before safety-critical reliance"])
    elif kind == "disability_emergency":
        consent = _truthy(ctx, "consent", "person_consented")
        immediate = _truthy(ctx, "immediate_danger")
        level = "red" if immediate else "yellow" if not consent else "green"
        out = _result(kind, level,
                      "Accessible emergency plan centred on the person's own choices.",
                      ["ask preferred communication: text, voice, captions, sign-language interpreter or pictograms",
                       "share location/details only with consent or emergency necessity",
                       "plan step-free route, medication/equipment power and support person",
                       "confirm the person understood; never invent sign language"],
                      missing=[] if consent else ["person's consent/preferences"],
                      boundaries=["qualified interpreters for sign language; no covert location sharing"])
    elif kind == "small_business_no_staff":
        essential = _truthy(ctx, "essential_service", "perishable_stock")
        level = "yellow" if essential else "green"
        out = _result(kind, level, "No-staff day plan: reduce/close safely rather than promise normal service.",
                      ["owner decides reduced hours, closure or trusted cover",
                       "draft customer notice and update channels only after owner approval",
                       "protect perishables, cash, keys and pending orders",
                       "record lost sales/tasks for later follow-up"],
                      draft="Draft: today we operate with reduced hours due to staff absence. Thank you for understanding.",
                      boundaries=["no automatic customer message, refund or hiring"])
    elif kind == "crop_loss":
        contamination = _truthy(ctx, "contamination_suspected",
                                "chemical_spill")
        level = "red" if contamination else "yellow"
        out = _result(kind, level,
                      "Possible contamination: stop sale/use and call competent authority/agronomist." if contamination
                      else "Crop-loss record and recovery checklist; agronomist/insurer decides claims.",
                      ["photograph and map affected area, dates, weather and inputs",
                       "estimate loss separately from confirmed loss",
                       "ask agronomist/cooperative about safe disposal and next planting",
                       "draft insurer/lender notice for farmer approval; submit nothing automatically"],
                      boundaries=["no insurance claim, loan or chemical recommendation automatically"])
    elif kind == "price_surge":
        before = _number(ctx, "previous_price", 0)
        now = _number(ctx, "current_price", 0)
        pct = ((now - before) / before * 100.0) if before > 0 and now >= 0 else None
        essential = _truthy(ctx, "essential_item")
        level = "yellow" if essential or (pct is not None and pct >= 25) else "green"
        summary = ("Price surge recorded; compare alternatives and budget before any purchase."
                   if pct is None else
                   f"Price changed by {pct:.1f}%; compare alternatives and budget before any purchase.")
        out = _result(kind, level, summary, [
            "verify price, unit size, fees and date from the seller",
            "compare equivalent alternatives and total cost, not headline price only",
            "check budget and essential needs; seek local assistance if unaffordable",
            "human decides and buys; nothing is purchased automatically",
        ], boundaries=["no purchase, price guarantee or financial advice"],
            record_fields=["previous price", "current price", "unit", "date/source"])
    else:
        out = _result(kind or "unknown", "yellow",
                      "Unknown situation: a human must describe facts, risks and desired outcome first.",
                      ["record what happened, who is affected and any immediate danger",
                       "call official emergency services if anyone is in danger",
                       "choose the closest supported situation or ask a responsible human"],
                      missing=["supported situation", "facts", "immediate-risk check"],
                      boundaries=["unknown situations are never auto-executed"])

    if sensitive:
        out["alerts"].append(
            "sensitive value supplied and not echoed: remove it and use official channels")
        if out["level"] == "green":
            out["level"] = "yellow"
            out["requires_human_approval"] = True
    out["supported"] = kind in SUPPORTED_SITUATIONS
    return out


def real_world_situations_report() -> dict:
    """Coverage summary for documentation and notebooks."""
    return {
        "situations": list(SUPPORTED_SITUATIONS),
        "count": len(SUPPORTED_SITUATIONS),
        "mode": "plan/draft/check/alert/record only",
        "executes": False,
        "boundaries": list(_BASE_BOUNDARIES),
    }
