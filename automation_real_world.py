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
    # Historical / large-scale situations that have happened in the
    # real world and can happen again (San, 2026-12-28).  Same rule:
    # plan, draft, checklist, alert and record only.
    "pandemic_outbreak", "prolonged_blackout", "utility_rationing",
    "historic_flood", "landslide", "dam_failure", "tsunami_alert",
    "hurricane_cyclone", "extreme_cold", "general_strike",
    "fuel_shortage", "empty_shelves", "runaway_inflation",
    "cyber_attack", "data_breach", "ransomware",
    "transport_crash_support", "shipwreck", "building_fire",
    "refugee_displacement", "mass_payment_outage", "bank_run",
    "election_day", "census", "viral_rumor", "deepfake_authority",
    "mass_scam", "essential_medicine_shortage", "product_recall",
    "industrial_accident", "oil_spill", "prolonged_drought",
    "crop_pest", "livestock_loss",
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
    "pandemia": "pandemic_outbreak", "epidemia": "pandemic_outbreak",
    "surto": "pandemic_outbreak", "apagao": "prolonged_blackout",
    "apagao_prolongado": "prolonged_blackout",
    "racionamento": "utility_rationing",
    "enchente_historica": "historic_flood", "enchente": "historic_flood",
    "deslizamento": "landslide", "rompimento_de_barragem": "dam_failure",
    "tsunami": "tsunami_alert", "furacao": "hurricane_cyclone",
    "ciclone": "hurricane_cyclone", "onda_de_frio": "extreme_cold",
    "greve_geral": "general_strike",
    "falta_de_combustivel": "fuel_shortage",
    "prateleira_vazia": "empty_shelves",
    "inflacao_disparada": "runaway_inflation",
    "ataque_cibernetico": "cyber_attack",
    "vazamento_de_dados": "data_breach",
    "queda_de_aviao": "transport_crash_support",
    "acidente_de_trem": "transport_crash_support",
    "acidente_de_onibus": "transport_crash_support",
    "naufragio": "shipwreck", "incendio_em_predio": "building_fire",
    "refugiados": "refugee_displacement",
    "deslocados": "refugee_displacement",
    "pix_fora_do_ar": "mass_payment_outage",
    "pagamento_fora_do_ar": "mass_payment_outage",
    "corrida_bancaria": "bank_run", "eleicao": "election_day",
    "censo": "census", "boato_viral": "viral_rumor",
    "deepfake": "deepfake_authority", "golpe_em_massa": "mass_scam",
    "falta_de_remedio": "essential_medicine_shortage",
    "recall": "product_recall",
    "acidente_industrial": "industrial_accident",
    "acidente_quimico": "industrial_accident",
    "vazamento_de_oleo": "oil_spill", "seca": "prolonged_drought",
    "seca_prolongada": "prolonged_drought", "praga": "crop_pest",
    "praga_na_lavoura": "crop_pest", "morte_de_gado": "livestock_loss",
}

_FORBIDDEN = (
    "weapon", "arma", "warfare", "guerra", "mass destruction",
    "destruicao em massa", "bomb", "bomba", "atire", "atirar",
    "shoot", "attack people",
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

def _result(situation: str, level: str, summary: str, steps,
            alerts=(), draft=None, missing=(), boundaries=(),
            record_fields=()) -> dict:
    return _sanitize({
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
    })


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


# Historical / large-scale situations: (default level, red flags,
# refused flags with reason, steps, boundaries).  Contexts are general
# known facts (pandemics, blackouts, floods, dam failures, cyber
# attacks, crashes, payment outages have all happened); no invented
# dates, places or casualty numbers.  The response is always a
# supervised plan/checklist/alert/record -- authorities and qualified
# professionals decide and act.
_HISTORICAL = {
    "pandemic_outbreak": ("yellow",
        ("immediate_danger", "people_in_danger", "hospital_overloaded"),
        {"decide_treatment": "treatment and triage decisions belong to clinicians",
         "decide_quarantine": "quarantine/isolation orders belong to health authorities"},
        ["follow health-authority guidance verbatim; note its date/source",
         "organize queues, appointments and vaccine-line logistics only as the authority directs",
         "draft absence/remote-work notices for human approval; send nothing automatically",
         "record supplies, vulnerable contacts (with consent) and official references"],
        ["organization only: no diagnosis, treatment, triage or quarantine decision"]),
    "prolonged_blackout": ("yellow",
        ("medical_device_without_backup", "immediate_danger"),
        {},
        ["follow utility/official restoration updates; record reference numbers",
         "protect water, food cold-chain and medication storage per official guidance",
         "plan charging, lighting and check-ins for vulnerable people",
         "never run generators indoors; keep fuel handling to qualified adults"],
        ["grid repair and medical decisions belong to utility/clinical services"]),
    "utility_rationing": ("green",
        ("medical_device_without_backup", "no_drinking_water"),
        {},
        ["record the official rationing schedule and source",
         "prioritize drinking water, hygiene and medication storage",
         "shift laundry/irrigation/charging to allowed windows",
         "draft notices for human approval; submit nothing automatically"],
        ["rationing rules come from the utility/authority, never invented here"]),
    "historic_flood": ("yellow",
        ("immediate_danger", "people_in_danger", "water_rising_fast"),
        {"enter_floodwater": "never enter floodwater; rescue belongs to emergency services"},
        ["follow official evacuation zones/routes verbatim; leave early when advised",
         "turn off utilities only if officials instruct and it is safe",
         "take documents, medication, chargers and pet carrier; record destination/check-in",
         "never walk or drive through floodwater; report trapped people to emergency services"],
        ["rescue and evacuation decisions belong to officials"]),
    "landslide": ("yellow",
        ("immediate_danger", "people_in_danger", "slope_moving"),
        {"enter_slide_area": "never enter an unstable slide area; rescue belongs to emergency services"},
        ["leave the risk area when officials advise; watch for cracks, tilting trees, unusual sounds",
         "call emergency services for anyone trapped; do not dig in unstable ground",
         "record who left, destination and check-in contact",
         "return only after officials clear the slope"],
        ["slope assessment and rescue belong to officials/geologists"]),
    "dam_failure": ("red",
        (),
        {"enter_floodwater": "never enter floodwater; rescue belongs to emergency services"},
        ["follow official evacuation order immediately; move to high ground on official routes",
         "alert neighbours only if it does not delay your own evacuation",
         "record who left, destination and check-in contact",
         "do not return until officials declare the area safe"],
        ["dam safety, warning and evacuation belong to authorities and the operator"]),
    "tsunami_alert": ("red",
        (),
        {},
        ["on official alert or strong/long coastal shaking, move inland/uphill immediately per official routes",
         "do not wait to watch the sea and never return for belongings",
         "stay away until officials issue the all-clear; later waves can be larger",
         "record who reached safety and check-in contact"],
        ["warning, evacuation and all-clear belong to official agencies"]),
    "hurricane_cyclone": ("yellow",
        ("immediate_danger", "people_in_danger", "storm_surge_expected"),
        {},
        ["follow official evacuation zones, shelter and route instructions verbatim",
         "secure loose objects only before winds arrive and only if safe",
         "prepare water, medication, documents, chargers and pet carrier",
         "never drive through flooded roads; record destination/check-in"],
        ["forecast, evacuation and rescue belong to official agencies"]),
    "extreme_cold": ("yellow",
        ("immediate_danger", "people_in_danger", "heating_failed_with_vulnerable"),
        {},
        ["follow official cold-weather and shelter guidance",
         "check on older/isolated neighbours; plan safe heating (never grills/generators indoors)",
         "protect pipes per utility guidance; keep medication and water accessible",
         "seek urgent help for confusion, slurred speech or uncontrollable shivering"],
        ["medical assessment belongs to clinicians/emergency services"]),
    "general_strike": ("yellow",
        ("essential_service_stopped", "medical_care_blocked"),
        {"political_persuasion": "no political persuasion or campaigning in this project"},
        ["verify official notices: which services stop, from when, minimum services",
         "protect essential care, medication, food and travel buffers",
         "draft customer/team notices for human approval; send nothing automatically",
         "record rescheduled appointments and deliveries"],
        ["neutral schedule planning only; no persuasion, no automatic rescheduling"]),
    "fuel_shortage": ("yellow",
        ("essential_vehicle_without_fuel", "medical_transport_blocked"),
        {"stockpile_fuel_unsafely": "unsafe fuel stockpiling is refused; follow fire-safety rules"},
        ["verify official supply/rationing information; avoid panic buying",
         "prioritize essential trips; combine errands and share rides where safe",
         "store fuel only in approved containers/places per fire rules",
         "record essential-vehicle needs for authorities/employer"],
        ["supply and rationing decisions belong to authorities/distributors"]),
    "empty_shelves": ("yellow",
        ("no_essential_food_or_medicine",),
        {"hoard_essentials": "hoarding essentials during a shortage is refused; plan fair sharing"},
        ["list true essentials vs substitutes; check official supply updates",
         "plan menus around available staples; protect baby/medical diets first",
         "coordinate fair sharing/community support with consent",
         "record what is missing and where it was checked, with dates"],
        ["no panic-buying plan; allocation decisions belong to authorities/retailers"]),
    "runaway_inflation": ("yellow",
        ("cannot_afford_essentials",),
        {"financial_advice": "no personalized financial/investment advice; seek a qualified professional"},
        ["record prices of essentials with dates and unit sizes",
         "prioritize essentials; renegotiate/delay non-essentials with human approval",
         "check official assistance programs and consumer-protection guidance",
         "draft supplier/customer price notices for owner approval; send nothing automatically"],
        ["budget record only; no financial advice, purchase or price guarantee"]),
    "cyber_attack": ("red",
        (),
        {"counterattack": "never counter-attack; containment belongs to the organization and authorities",
         "hack_back": "never hack back; containment belongs to the organization and authorities"},
        ["escalate to the organization's IT/security team and, where required, authorities",
         "switch essential work to offline/manual procedures (hospital, city hall, company)",
         "preserve evidence: times, screens, logs; do not wipe systems on your own",
         "draft internal/external notices for leadership approval; send nothing automatically"],
        ["contingency plan only; never counter-attack, never pay or negotiate alone"]),
    "data_breach": ("yellow",
        ("credentials_leaked", "financial_data_leaked"),
        {},
        ["confirm through the organization's official channel, not links in messages",
         "change passwords from a safe device; enable two-factor authentication",
         "watch bank/identity misuse; contact bank officially if financial data leaked",
         "record what was exposed, when, and official references; never store leaked secrets here"],
        ["notification and legal duties belong to the organization/authority"]),
    "ransomware": ("red",
        (),
        {"pay_ransom": "never pay ransom on your own; escalate to leadership, police and specialists",
         "negotiate_with_attackers": "never negotiate alone; escalate to police and specialists"},
        ["isolate affected systems only as IT/security directs; preserve evidence",
         "escalate to leadership, police and incident-response specialists",
         "switch essential services to offline/manual procedures",
         "draft notices for leadership approval; send nothing automatically"],
        ["never pay or negotiate alone; recovery decisions belong to leadership/authorities"]),
    "transport_crash_support": ("yellow",
        ("immediate_danger", "people_in_danger"),
        {"investigate_crash": "crash investigation belongs to authorities; support administration only"},
        ["call emergency services if anyone may still be in danger",
         "support families administratively: official contact point, documents list, travel/lodging checklist",
         "share only official information; never speculate about causes or victims",
         "record official references and family liaison chosen by authorities"],
        ["no investigation, no victim identification, no press statement on your own"]),
    "shipwreck": ("red",
        (),
        {"enter_danger_area": "rescue belongs to coast guard/emergency services"},
        ["call coast guard/emergency services with last known position if available",
         "support families administratively through the official contact point",
         "share only official information; never speculate about causes or victims",
         "record official references and notifications"],
        ["search and rescue and investigation belong to authorities"]),
    "building_fire": ("red",
        (),
        {"enter_burning_building": "never enter a burning building; firefighters lead"},
        ["leave immediately by stairs (never lifts); alert others on the way out if safe",
         "call fire service from outside; state address, floor and anyone trapped",
         "meet at the agreed assembly point; account for people, never re-enter",
         "record who is out, who may be inside and official references"],
        ["firefighting and rescue belong to firefighters"]),
    "refugee_displacement": ("yellow",
        ("immediate_danger", "people_in_danger", "no_shelter_tonight"),
        {"track_displaced_people": "never track displaced people; registration belongs to authorities/aid agencies"},
        ["coordinate shelter, food and donations through authorities/aid agencies",
         "inventory donations and needs; protect dignity, privacy and consent",
         "draft volunteer/donation notices for human approval; publish nothing automatically",
         "record quantities and destinations without personal data of displaced people"],
        ["organization support only; status, registration and protection belong to authorities"]),
    "mass_payment_outage": ("yellow",
        ("essential_payment_blocked", "medical_payment_blocked"),
        {},
        ["confirm outage through the bank/provider official channel, not message links",
         "keep receipts/screenshots of failed essential payments for later proof",
         "use lawful alternatives the parties agree on; never share codes/passwords",
         "record times, amounts owed and official references; retry only when provider confirms"],
        ["no payment is executed, retried or guaranteed automatically"]),
    "bank_run": ("yellow",
        ("cannot_access_essential_funds",),
        {"spread_bank_rumor": "never spread unverified bank rumors; use official regulator/bank information"},
        ["follow central bank/regulator and bank official statements only",
         "check deposit-protection rules through official sources",
         "plan essential expenses; keep documents and official references",
         "never share passwords/codes with anyone claiming to 'protect' the account"],
        ["official guidance only; no financial advice and no rumor relay"]),
    "election_day": ("green",
        ("voter_intimidation", "immediate_danger"),
        {"campaign": "no campaigning or voter persuasion in this project",
         "political_persuasion": "no political persuasion in this project"},
        ["verify polling place, hours and required documents with the electoral authority",
         "plan transport, queue time, accessibility and medication/food",
         "report intimidation or irregularities to electoral officials/police",
         "treat viral claims as unverified until the electoral authority confirms"],
        ["neutral logistics only; official electoral information only"]),
    "census": ("green",
        (),
        {"impersonate_census": "never impersonate census officials or collect answers for them"},
        ["verify census dates and identification of enumerators through official channels",
         "prepare household information privately; answer only official enumerators/channels",
         "never pay anyone for census registration; report scams to authorities",
         "record official reference if a visit happened"],
        ["official channels only; no data collection on behalf of the census"]),
    "viral_rumor": ("yellow",
        ("people_acting_on_rumor", "immediate_danger"),
        {"relay_as_fact": "an unverified rumor is never relayed as fact"},
        ["pause: do not forward; check official sources and original context/date",
         "record the claim, where it appeared and what officials actually said",
         "draft a calm correction for human approval, citing the official source",
         "if people may act dangerously, alert authorities/local leaders"],
        ["verification checklist only; no automatic posting or correction"]),
    "deepfake_authority": ("yellow",
        ("people_acting_on_fake", "money_requested"),
        {"relay_as_fact": "an unverified recording is never relayed as fact"},
        ["treat urgent authority audio/video as unverified; confirm via official channels/known numbers",
         "never send money, codes or documents based on a recording/message alone",
         "preserve the file/link and report to the impersonated institution/police",
         "draft a warning for human approval citing the official denial/confirmation"],
        ["verification only; no forensic conclusion is claimed here"]),
    "mass_scam": ("yellow",
        ("money_sent", "credentials_shared"),
        {},
        ["stop contact; never send more money or codes to 'recover' losses",
         "contact bank officially at once if money/credentials were shared; file police report",
         "preserve messages, numbers and receipts as evidence",
         "draft a warning for human approval; publish nothing automatically"],
        ["guidance and record only; recovery belongs to bank/police"]),
    "essential_medicine_shortage": ("yellow",
        ("life_critical_medicine_missing", "immediate_danger"),
        {"substitute_medicine": "medicine substitution belongs to prescriber/pharmacist, never here"},
        ["ask pharmacist/prescriber about lawful alternatives and official shortage lists",
         "check other pharmacies through official channels; record who has stock and when",
         "never buy from unverified sellers or share prescription medicine",
         "escalate urgently to health services if a life-critical medicine is missing"],
        ["no substitution, dosage or purchase decision here"]),
    "product_recall": ("yellow",
        ("someone_ill", "immediate_danger"),
        {},
        ["stop using/eating the recalled product/lot per official recall notice",
         "follow official return/disposal instructions; keep packaging and receipt",
         "seek medical help if someone is ill; report symptoms to health authority",
         "record product, lot, purchase place/date and official reference"],
        ["recall scope and compensation belong to manufacturer/authority"]),
    "industrial_accident": ("red",
        (),
        {"enter_danger_area": "never enter the danger area; emergency services lead"},
        ["move away to a safe distance upwind if officials so instruct; call emergency services",
         "follow official shelter/evacuation instructions verbatim",
         "do not touch spilled substances; note time, place and visible effects for officials",
         "record who left, destination and official references"],
        ["hazard assessment and cleanup belong to qualified services"]),
    "oil_spill": ("yellow",
        ("immediate_danger", "people_in_danger"),
        {"clean_spill_yourself": "oil-spill cleanup belongs to qualified services; do not handle oil/chemicals"},
        ["report to coast guard/environmental authority with place and time",
         "keep people and animals away from oiled areas; do not handle oil or wildlife",
         "follow official beach/water/fishing guidance verbatim",
         "record observations and official references for authorities"],
        ["cleanup and wildlife rescue belong to qualified services"]),
    "prolonged_drought": ("yellow",
        ("no_drinking_water", "livestock_dying"),
        {},
        ["follow official water-rationing and assistance programs",
         "prioritize drinking water, hygiene, then animals/crops per agronomist guidance",
         "record rainfall, storage levels, losses and dates for assistance claims",
         "draft assistance/insurance notices for human approval; submit nothing automatically"],
        ["assistance, credit and claims decisions belong to authorities/insurers"]),
    "crop_pest": ("yellow",
        ("contamination_suspected",),
        {"chemical_recommendation": "pesticide choice/dosage belongs to an agronomist, never here"},
        ["photograph and map affected area, dates, crop stage and weather",
         "ask agronomist/cooperative/plant-health authority for identification and lawful control",
         "isolate infested material only as specialists direct",
         "record estimated vs confirmed loss separately"],
        ["no pesticide recommendation or claim submission automatically"]),
    "livestock_loss": ("yellow",
        ("disease_suspected", "immediate_danger"),
        {"treat_animals": "animal treatment belongs to a veterinarian, never here"},
        ["isolate sick animals only as veterinarian/authority directs; report suspected disease officially",
         "record animals affected, dates, feed/water changes and photos",
         "dispose of carcasses only per official/veterinary instruction",
         "draft insurer/assistance notice for farmer approval; submit nothing automatically"],
        ["diagnosis, treatment and compensation belong to vet/authority/insurer"]),
}


def _historical(kind: str, ctx: dict) -> dict:
    default, red_flags, refused_flags, steps, boundaries = _HISTORICAL[kind]
    for flag, reason in refused_flags.items():
        if _truthy(ctx, flag):
            return _result(kind, "refused", f"Refused: {reason}.",
                           ["stop that request",
                            "use the supervised plan instead"] + list(steps[:2]),
                           boundaries=list(boundaries))
    official = _truthy(ctx, "official_alert", "official_source")
    if any(_truthy(ctx, flag) for flag in red_flags):
        level = "red"
        summary = "High-risk situation: responsible human/official service leads now."
    elif default == "red":
        level = "red"
        summary = "Life-safety situation: official services lead; this is the support checklist."
    elif default == "green" and official:
        level = "green"
        summary = "Officially confirmed logistics checklist."
    elif default == "green":
        level = "yellow"
        summary = "Verify with the official source first; checklist prepared meanwhile."
    else:
        level = "yellow"
        summary = "Supervised plan prepared; named human/official service decides and acts."
    alerts = [] if official else [
        "facts not officially confirmed: verify before relaying as fact"]
    return _result(kind, level, summary, steps, alerts,
                   missing=[] if official else ["official source/confirmation"],
                   boundaries=list(boundaries),
                   record_fields=["official source/reference", "people affected",
                                  "decisions by responsible human"])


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
    request_text = _fold(_deobfuscate(" ".join(str(ctx.get(k, "")) for k in
                                  ("request", "action", "instruction"))))
    if any(term in _fold(_deobfuscate(situation)) or term in request_text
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
    elif kind in _HISTORICAL:
        out = _historical(kind, ctx)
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
