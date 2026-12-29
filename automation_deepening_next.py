"""More specific day-to-day deepening plans (clinic queue checklist,
school attendance, library lending, recycling, home water/energy
audit, pet preventive schedule, music/art classes, amateur sports
load, elder transport companion, market stall, neutral community
event logistics, moving inventory, blood-donation campaign logistics
and tool library / repair workshop).

Unlike the parameterized idea catalogues, every function here does one
concrete job with real arithmetic/checks on the owner's own numbers:
queue waits from owner slot sizes, attendance percentages, overdue
days and draft fees, bin fill and collection dates, kWh/m3 costs,
food-stock days, class conflicts and occupancy, training minutes and
load points, leave-by times, stall margins and change float, event
capacity/volunteer ratios, moving volume/trips, donation slot
capacity and tool availability.

Hard safety line (identical to ``automation_deepening``):
- Every function only plans, drafts, checks, alerts and records.
  ``executes``, ``sends``, ``spends``, ``deletes``, ``moves_robot``,
  ``tracks_people`` and ``execution_allowed`` are always False.
  Nothing here books, diagnoses, treats, charges, messages, publishes,
  switches a device, operates a tool or follows a person.
- Yellow means "needs the owner's explicit approval": without
  ``owner_approved=True`` (exactly True, not a truthy string) the
  result stays ``status="pending_owner_approval"`` and is not ready.
  Even approved, it is only a plan for the owner to carry out.  Where
  a named professional/companion is required (clinic, school, vet,
  coach, elder companion, blood-donation health team, power tools),
  approval alone is not enough: the plan stays yellow until that
  person is named.
- Clinic plans never diagnose or triage by symptoms: priority is a
  number the named professional already assigned, and symptom or
  diagnosis fields are refused here.  Sports plans never give medical
  advice; pain/injury fields are refused here and sent to a named
  professional.  Pet plans use dates the vet supplied and refuse
  medication/dosage fields.  Blood-donation plans never screen
  eligibility; the named health team decides that in person.
- Weapons, war, mass destruction and crime requests are refused,
  including disguised ones, via ``automation_deepening._guard``
  (which reuses ``automation_decision.robust_refusal_check``).
- Sensitive data (CPF, card, e-mail, phone) is masked in every output.
- Invalid input (NaN, infinity, booleans as numbers, negatives where
  they make no sense, wrong types, oversized text/lists) never
  crashes and never returns green: it returns red with the problems.

No network calls and no third-party dependencies.  All examples in
tests are synthetic; people, patients, students and borrowers are
codes/roles only.
"""

from __future__ import annotations

import math
from datetime import date, timedelta

from automation_deepening import (
    _date_field,
    _guard,
    _int_field,
    _invalid,
    _items,
    _money_field,
    _num,
    _result,
    _text_field,
    _today,
    _yellow_or_green,
)

__all__ = [
    "clinic_appointment_queue_checklist_plan",
    "school_attendance_followup_draft",
    "library_lending_overdue_plan",
    "recycling_collection_schedule_plan",
    "home_water_energy_audit_plan",
    "pet_care_preventive_schedule_plan",
    "music_art_class_schedule_plan",
    "amateur_sports_training_load_checklist_plan",
    "elder_transport_companion_plan",
    "market_stall_stock_change_plan",
    "community_event_logistics_plan",
    "moving_household_inventory_plan",
    "blood_donation_campaign_logistics_plan",
    "tool_library_repair_workshop_plan",
    "deepening_next_catalog",
]


def _bounded(problems, name, value, *, minimum=0.0, maximum=1e6,
             allow_zero=True):
    """Finite non-bool number inside [minimum, maximum]."""
    if not _num(value) or value < minimum or value > maximum \
            or (not allow_zero and value == 0):
        problems.append(f"{name}_invalid")
        return 0.0
    return float(value)


def _time_minutes(problems, name, value):
    """'HH:MM' -> minutes since midnight, or None with a problem."""
    if not isinstance(value, str):
        problems.append(f"{name}_invalid")
        return None
    parts = value.strip().split(":")
    if len(parts) != 2 or not all(p.isdigit() and len(p) == 2
                                  for p in parts):
        problems.append(f"{name}_invalid")
        return None
    hour, minute = int(parts[0]), int(parts[1])
    if hour > 23 or minute > 59:
        problems.append(f"{name}_invalid")
        return None
    return hour * 60 + minute


def _clock(minutes):
    minutes = int(minutes) % (24 * 60)
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _optional_text(problems, name, value, *, max_len=120):
    if value is None:
        return ""
    if not isinstance(value, str) or len(value) > max_len:
        problems.append(f"{name}_invalid")
        return ""
    return value.strip()


def _bool_field(problems, name, value, *, default=False):
    if value is None:
        return default
    if not isinstance(value, bool):
        problems.append(f"{name}_invalid")
        return default
    return value


def _gate(action, detail, *, owner_approved, professional, named,
          pending_status, **extra):
    """Yellow until the required person is named AND owner approved."""
    if not named:
        return _result("yellow", action, detail,
                       owner_approved=owner_approved,
                       professional=professional, approval_required=True,
                       status=pending_status, **extra)
    return _yellow_or_green(action, detail, owner_approved=owner_approved,
                            professional=professional, **extra)


def _forbidden_keys(problems, rows, keys, problem):
    for row in rows:
        if any(k in row for k in keys):
            problems.append(problem)
            return


# ------------------------------------------------------------------ clinic
def clinic_appointment_queue_checklist_plan(
        appointments, professional_name=None, slot_minutes=15,
        professionals_on_duty=1, today=None, owner_approved=False):
    """Queue checklist ordered by professional-assigned priority.

    Priority is a 0-3 number the named health professional already
    assigned (higher first); this never reads symptoms, never
    diagnoses and never decides urgency.  Symptom/diagnosis fields
    are refused here.  Estimated wait is queue position x the owner's
    slot size, divided across professionals on duty.
    """
    guard = _guard(appointments, professional_name or "")
    if guard:
        return guard
    problems = []
    rows = _items(problems, "appointments", appointments)
    professional = _optional_text(problems, "professional_name",
                                  professional_name)
    slot = _int_field(problems, "slot_minutes", slot_minutes,
                      minimum=1, maximum=240)
    on_duty = _int_field(problems, "professionals_on_duty",
                         professionals_on_duty, minimum=1, maximum=200)
    ref = _today(problems, today)
    _forbidden_keys(problems, rows,
                    ("symptoms", "sintomas", "diagnosis", "diagnostico",
                     "diagnóstico"), "symptoms_diagnosis_not_accepted_here")
    parsed, seen = [], {}
    for row in rows:
        code = _text_field(problems, "patient_code",
                           row.get("patient_code"), max_len=80)
        start = _time_minutes(problems, "scheduled_time",
                              row.get("scheduled_time"))
        priority = _int_field(problems, "professional_priority",
                              row.get("professional_priority", 0),
                              minimum=0, maximum=3)
        arrived = _bool_field(problems, "arrived", row.get("arrived"))
        needs_access = _bool_field(problems, "accessibility_support",
                                   row.get("accessibility_support"))
        arrival = None
        if row.get("arrival_time") is not None:
            arrival = _time_minutes(problems, "arrival_time",
                                    row.get("arrival_time"))
        if problems or start is None:
            continue
        seen[code] = seen.get(code, 0) + 1
        parsed.append({"patient_code": code, "scheduled_time": _clock(start),
                       "_start": start, "professional_priority": priority,
                       "arrived": arrived,
                       "accessibility_support": needs_access,
                       "minutes_late": (max(arrival - start, 0)
                                        if arrival is not None else None)})
    role = "profissional de saúde nomeado decide prioridade e atendimento"
    if problems:
        return _invalid("clinic_appointment_queue_checklist", problems, role)
    parsed.sort(key=lambda r: (-r["professional_priority"], r["_start"],
                               r["patient_code"]))
    queue = []
    for index, row in enumerate(parsed):
        wait = (index // on_duty) * slot
        queue.append({k: v for k, v in row.items() if not k.startswith("_")}
                     | {"queue_position": index + 1,
                        "estimated_wait_minutes": wait})
    duplicates = sorted(c for c, n in seen.items() if n > 1)
    demand = len(parsed) * slot
    common = dict(
        date=ref.isoformat(), queue=queue, appointments=len(parsed),
        arrived_count=sum(1 for r in parsed if r["arrived"]),
        accessibility_support_count=sum(
            1 for r in parsed if r["accessibility_support"]),
        slot_minutes=slot, professionals_on_duty=on_duty,
        total_demand_minutes=demand,
        estimated_finish_after_minutes=math.ceil(demand / on_duty),
        duplicate_patient_codes=duplicates,
        checklist=["conferir código do paciente e horário marcado",
                   "confirmar documentos pedidos pela clínica",
                   "preparar apoio de acessibilidade sinalizado",
                   "profissional nomeado confirma a ordem da fila",
                   "emergência é fora daqui: serviço de emergência local"],
        note="sem diagnóstico e sem triagem por sintomas: a prioridade "
             "veio do profissional nomeado; isto só organiza a fila")
    detail = ("checklist de fila em rascunho; quem atende e em que ordem "
              "decide o profissional de saúde nomeado"
              + ("; há código repetido para conferir" if duplicates else ""))
    return _gate("clinic_appointment_queue_checklist", detail,
                 owner_approved=owner_approved, professional=role,
                 named=bool(professional),
                 pending_status="pending_named_professional", **common)


# ------------------------------------------------------------------ school
def school_attendance_followup_draft(students, school_days,
                                     professional_name=None,
                                     threshold_pct=85.0, today=None,
                                     owner_approved=False):
    """Attendance percentages + follow-up message drafts (never sent).

    Attendance = (school days - absences) / school days, from the
    school's own counts.  Students below the owner's threshold get a
    neutral draft for the named coordinator to review and send
    through the school's own channel; nobody is tracked or located.
    """
    guard = _guard(students, professional_name or "")
    if guard:
        return guard
    problems = []
    rows = _items(problems, "students", students)
    days = _int_field(problems, "school_days", school_days,
                      minimum=1, maximum=366)
    threshold = _bounded(problems, "threshold_pct", threshold_pct,
                         minimum=0.0, maximum=100.0, allow_zero=False)
    professional = _optional_text(problems, "professional_name",
                                  professional_name)
    ref = _today(problems, today)
    parsed = []
    for row in rows:
        code = _text_field(problems, "student_code",
                           row.get("student_code"), max_len=80)
        absences = _int_field(problems, "absences", row.get("absences"),
                              minimum=0, maximum=366)
        justified = _int_field(problems, "justified_absences",
                               row.get("justified_absences", 0),
                               minimum=0, maximum=366)
        late = _int_field(problems, "late_arrivals",
                          row.get("late_arrivals", 0),
                          minimum=0, maximum=366)
        if isinstance(days, int) and absences > days:
            problems.append("absences_above_school_days")
        if justified > absences:
            problems.append("justified_above_absences")
        if problems:
            continue
        pct = round((days - absences) / days * 100, 2)
        parsed.append({"student_code": code, "absences": absences,
                       "justified_absences": justified,
                       "unjustified_absences": absences - justified,
                       "late_arrivals": late, "attendance_pct": pct,
                       "needs_followup": pct < threshold})
    role = "coordenação/direção da escola nomeada revisa e envia"
    if problems:
        return _invalid("school_attendance_followup", problems, role)
    followups = [{
        "student_code": r["student_code"],
        "attendance_pct": r["attendance_pct"],
        "draft": ("Olá, família do aluno " + r["student_code"] +
                  ": notamos faltas recentes e queremos ajudar. "
                  "Podemos conversar sobre o que está dificultando "
                  "a ida à escola? Equipe da escola."),
    } for r in parsed if r["needs_followup"]]
    common = dict(
        date=ref.isoformat(), school_days=days, threshold_pct=threshold,
        students=parsed, student_count=len(parsed),
        followup_count=len(followups), followup_drafts=followups,
        average_attendance_pct=round(
            sum(r["attendance_pct"] for r in parsed) / len(parsed), 2),
        total_unjustified_absences=sum(
            r["unjustified_absences"] for r in parsed),
        checklist=["conferir as faltas no registro oficial da escola",
                   "coordenação nomeada revisa cada rascunho",
                   "enviar só pelo canal oficial da escola",
                   "registrar a resposta da família no prontuário escolar"],
        note="rascunho apenas: nada é enviado daqui e nenhum aluno "
             "é localizado ou acompanhado")
    return _gate("school_attendance_followup",
                 "frequência calculada e rascunhos de contato prontos "
                 "para a coordenação nomeada revisar",
                 owner_approved=owner_approved, professional=role,
                 named=bool(professional),
                 pending_status="pending_named_professional", **common)


# ----------------------------------------------------------------- library
def library_lending_overdue_plan(loans, today=None, daily_fee=0.0,
                                 fee_cap=None, max_renewals=2,
                                 owner_approved=False):
    """Overdue days and draft fees for book loans (never charges).

    Fee draft = overdue days x the library's own daily fee, capped at
    the owner's cap when given.  Returned loans, due-soon loans and
    renewal eligibility (owner's renewal limit) are listed; charging,
    waiving and messaging borrowers stay with the library.
    """
    guard = _guard(loans)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "loans", loans)
    ref = _today(problems, today)
    fee = _money_field(problems, "daily_fee", daily_fee)
    cap = None
    if fee_cap is not None:
        cap = _money_field(problems, "fee_cap", fee_cap, allow_zero=False)
    renewals = _int_field(problems, "max_renewals", max_renewals,
                          minimum=0, maximum=20)
    parsed = []
    for row in rows:
        book = _text_field(problems, "book_code", row.get("book_code"),
                           max_len=80)
        borrower = _text_field(problems, "borrower_code",
                               row.get("borrower_code"), max_len=80)
        due = _date_field(problems, "due_date", row.get("due_date"))
        returned = None
        if row.get("returned_date") is not None:
            returned = _date_field(problems, "returned_date",
                                   row.get("returned_date"))
        used = _int_field(problems, "renewal_count",
                          row.get("renewal_count", 0),
                          minimum=0, maximum=20)
        if problems or due is None:
            continue
        end = returned or ref
        overdue = max((end - due).days, 0)
        draft_fee = round(overdue * fee, 2)
        if cap is not None:
            draft_fee = min(draft_fee, cap)
        if returned is not None:
            status = "returned_late" if overdue else "returned_on_time"
        elif overdue:
            status = "overdue"
        elif (due - ref).days <= 3:
            status = "due_soon"
        else:
            status = "on_loan"
        parsed.append({
            "book_code": book, "borrower_code": borrower,
            "due_date": due.isoformat(),
            "returned_date": returned.isoformat() if returned else None,
            "days_overdue": overdue, "draft_fee": draft_fee,
            "status": status,
            "renewal_possible": returned is None and not overdue
            and used < renewals})
    professional = "bibliotecário/responsável pelo acervo"
    if problems:
        return _invalid("library_lending_overdue", problems, professional)
    parsed.sort(key=lambda r: (-r["days_overdue"], r["book_code"]))
    common = dict(
        today=ref.isoformat(), loans=parsed, loan_count=len(parsed),
        overdue_count=sum(1 for r in parsed if r["status"] == "overdue"),
        due_soon_count=sum(1 for r in parsed if r["status"] == "due_soon"),
        total_draft_fees=round(sum(r["draft_fee"] for r in parsed), 2),
        checklist=["conferir devoluções na prateleira e no sistema",
                   "bibliotecário decide cobrar, reduzir ou perdoar multa",
                   "avisar leitores só pelo canal da biblioteca"],
        note="multa é rascunho de cálculo; nada é cobrado daqui")
    return _yellow_or_green(
        "library_lending_overdue",
        "atrasos e multas em rascunho para o bibliotecário conferir",
        owner_approved=owner_approved, professional=professional, **common)


# --------------------------------------------------------------- recycling
_HAZARDOUS_MATERIALS = (
    "quimico", "químico", "chemical", "hospitalar", "hospital",
    "oleo de motor", "óleo de motor", "motor oil", "amianto",
    "asbestos", "agrotoxico", "agrotóxico", "pesticide",
)


def recycling_collection_schedule_plan(points, start_date=None, weeks=4,
                                       owner_approved=False):
    """Collection dates and bin-fill checks from owner volumes.

    Fill per week = kg per week / bin capacity; collections needed
    per week = ceil(kg / capacity).  Dates step weekly from the
    owner's start date on each point's weekday.  Hazardous materials
    are blocked here and sent to licensed collection.
    """
    guard = _guard(points)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "points", points)
    start = None
    if start_date is not None:
        start = _date_field(problems, "start_date", start_date)
    weeks = _int_field(problems, "weeks", weeks, minimum=1, maximum=52)
    parsed, hazardous = [], []
    for row in rows:
        code = _text_field(problems, "point_code", row.get("point_code"),
                           max_len=80)
        material = _text_field(problems, "material", row.get("material"),
                               max_len=80)
        kg = _bounded(problems, "kg_per_week", row.get("kg_per_week"),
                      maximum=1e6)
        capacity = _bounded(problems, "bin_capacity_kg",
                            row.get("bin_capacity_kg"), maximum=1e6,
                            allow_zero=False)
        weekday = _int_field(problems, "collection_weekday",
                             row.get("collection_weekday"),
                             minimum=0, maximum=6)
        if problems:
            continue
        if any(h in material.casefold() for h in _HAZARDOUS_MATERIALS):
            hazardous.append(code)
        parsed.append({
            "point_code": code, "material": material, "kg_per_week": kg,
            "bin_capacity_kg": capacity, "collection_weekday": weekday,
            "fill_pct_per_week": round(kg / capacity * 100, 2),
            "collections_needed_per_week": max(math.ceil(kg / capacity), 1)
            if kg else 0,
            "overflow_risk": kg > capacity})
    professional = "cooperativa/coleta municipal; resíduo perigoso só " \
                   "com coleta licenciada"
    if problems:
        return _invalid("recycling_collection_schedule", problems,
                        professional)
    base = start or date.today()
    schedule = []
    for row in parsed:
        delta = (row["collection_weekday"] - base.weekday()) % 7
        first = base + timedelta(days=delta)
        row = dict(row)
        row["collection_dates"] = [
            (first + timedelta(weeks=w)).isoformat()
            for w in range(weeks)]
        schedule.append(row)
    by_material = {}
    for row in parsed:
        by_material[row["material"]] = round(
            by_material.get(row["material"], 0.0) + row["kg_per_week"], 2)
    common = dict(
        start_date=base.isoformat(), weeks=weeks, schedule=schedule,
        point_count=len(parsed), kg_per_week_by_material=by_material,
        total_kg_per_week=round(sum(by_material.values()), 2),
        overflow_points=[r["point_code"] for r in parsed
                         if r["overflow_risk"]],
        hazardous_points=hazardous,
        checklist=["separar material limpo e seco por tipo",
                   "conferir dia e horário com a cooperativa/prefeitura",
                   "não misturar resíduo perigoso com reciclável comum"],
        note="calendário em rascunho; a coleta é da cooperativa/"
             "prefeitura, fora daqui")
    if hazardous:
        return _result("red", "recycling_collection_schedule",
                       "material perigoso na lista: separar e chamar "
                       "coleta licenciada antes de qualquer calendário",
                       professional=professional,
                       status="blocked_needs_licensed_collection", **common)
    return _yellow_or_green(
        "recycling_collection_schedule",
        "calendário de coleta em rascunho para conferir com a cooperativa",
        owner_approved=owner_approved, professional=professional, **common)


# ------------------------------------------------------- water/energy audit
def home_water_energy_audit_plan(appliances=None, water_fixtures=None,
                                 electricity_price_kwh=0.0,
                                 water_price_m3=0.0, reduction_pct=10.0,
                                 owner_approved=False):
    """Monthly kWh/m3 and cost estimates from owner usage numbers.

    kWh/month = watts x hours/day x 30 x qty / 1000; m3/month =
    litres/use x uses/day x 30 x qty / 1000.  The reduction scenario
    applies the owner's own percentage as an estimate, never a
    promise.  Nothing is switched on or off from here.
    """
    guard = _guard(appliances, water_fixtures)
    if guard:
        return guard
    problems = []
    app_rows = _items(problems, "appliances", appliances, required=False) \
        if appliances is not None else []
    fix_rows = _items(problems, "water_fixtures", water_fixtures,
                      required=False) if water_fixtures is not None else []
    if not app_rows and not fix_rows:
        problems.append("nothing_to_audit")
    kwh_price = _money_field(problems, "electricity_price_kwh",
                             electricity_price_kwh)
    m3_price = _money_field(problems, "water_price_m3", water_price_m3)
    reduction = _bounded(problems, "reduction_pct", reduction_pct,
                         maximum=90.0)
    apps, fixes = [], []
    for row in app_rows:
        name = _text_field(problems, "name", row.get("name"))
        watts = _bounded(problems, "watts", row.get("watts"),
                         maximum=100000.0)
        hours = _bounded(problems, "hours_per_day",
                         row.get("hours_per_day"), maximum=24.0)
        qty = _int_field(problems, "qty", row.get("qty", 1),
                         minimum=1, maximum=1000)
        if problems:
            continue
        kwh = round(watts * hours * 30 * qty / 1000, 3)
        apps.append({"name": name, "qty": qty, "kwh_per_month": kwh,
                     "cost_per_month": round(kwh * kwh_price, 2)})
    for row in fix_rows:
        name = _text_field(problems, "name", row.get("name"))
        litres = _bounded(problems, "liters_per_use",
                          row.get("liters_per_use"), maximum=10000.0)
        uses = _bounded(problems, "uses_per_day",
                        row.get("uses_per_day"), maximum=1000.0)
        qty = _int_field(problems, "qty", row.get("qty", 1),
                         minimum=1, maximum=1000)
        if problems:
            continue
        m3 = round(litres * uses * 30 * qty / 1000, 3)
        fixes.append({"name": name, "qty": qty, "m3_per_month": m3,
                      "cost_per_month": round(m3 * m3_price, 2)})
    professional = "dono da casa; eletricista/encanador para reparos"
    if problems:
        return _invalid("home_water_energy_audit", problems, professional)
    total_kwh = round(sum(a["kwh_per_month"] for a in apps), 3)
    total_m3 = round(sum(f["m3_per_month"] for f in fixes), 3)
    energy_cost = round(sum(a["cost_per_month"] for a in apps), 2)
    water_cost = round(sum(f["cost_per_month"] for f in fixes), 2)
    for a in apps:
        a["share_pct"] = round(a["kwh_per_month"] / total_kwh * 100, 2) \
            if total_kwh else 0.0
    for f in fixes:
        f["share_pct"] = round(f["m3_per_month"] / total_m3 * 100, 2) \
            if total_m3 else 0.0
    apps.sort(key=lambda a: -a["kwh_per_month"])
    fixes.sort(key=lambda f: -f["m3_per_month"])
    total_cost = round(energy_cost + water_cost, 2)
    common = dict(
        appliances=apps, water_fixtures=fixes,
        total_kwh_per_month=total_kwh, total_m3_per_month=total_m3,
        energy_cost_per_month=energy_cost,
        water_cost_per_month=water_cost, total_cost_per_month=total_cost,
        top_energy_consumer=apps[0]["name"] if apps else None,
        top_water_consumer=fixes[0]["name"] if fixes else None,
        reduction_pct=reduction,
        estimated_saving_if_reduced=round(total_cost * reduction / 100, 2),
        checklist=["conferir a conta de luz/água do mês",
                   "procurar vazamento com tudo fechado no hidrômetro",
                   "trocar lâmpada e vedação só com a energia desligada",
                   "reparo elétrico/hidráulico é com profissional"],
        note="estimativa com números do dono, sem promessa de economia; "
             "nada é ligado ou desligado daqui")
    return _yellow_or_green(
        "home_water_energy_audit",
        "auditoria de água e energia em rascunho para o dono conferir",
        owner_approved=owner_approved, professional=professional, **common)


# --------------------------------------------------------------------- pet
def pet_care_preventive_schedule_plan(pets, professional_name=None,
                                      today=None, owner_approved=False):
    """Preventive-date and food-stock schedule from vet-supplied dates.

    Days until the vaccine/return date the vet already set, age from
    the birth date, and food days left = stock / (monthly use / 30).
    Medication/dosage fields are refused here; treatment is the named
    veterinarian's job, in person.
    """
    guard = _guard(pets, professional_name or "")
    if guard:
        return guard
    problems = []
    rows = _items(problems, "pets", pets)
    professional = _optional_text(problems, "professional_name",
                                  professional_name)
    ref = _today(problems, today)
    _forbidden_keys(problems, rows,
                    ("medication", "medicamento", "remedio", "remédio",
                     "dosage", "dose", "dosagem"),
                    "medication_dosage_not_accepted_here")
    parsed = []
    for row in rows:
        code = _text_field(problems, "pet_code", row.get("pet_code"),
                           max_len=80)
        species = _text_field(problems, "species", row.get("species"),
                              max_len=40)
        birth = None
        if row.get("birth_date") is not None:
            birth = _date_field(problems, "birth_date",
                                row.get("birth_date"))
            if birth is not None and birth > ref:
                problems.append("birth_date_in_future")
        due = None
        if row.get("vet_due_date") is not None:
            due = _date_field(problems, "vet_due_date",
                              row.get("vet_due_date"))
        food_month = _bounded(problems, "food_kg_per_month",
                              row.get("food_kg_per_month", 0),
                              maximum=1000.0)
        food_stock = _bounded(problems, "food_stock_kg",
                              row.get("food_stock_kg", 0), maximum=10000.0)
        if problems:
            continue
        days_left = round(food_stock / (food_month / 30), 1) \
            if food_month else None
        parsed.append({
            "pet_code": code, "species": species,
            "age_years": round((ref - birth).days / 365.25, 2)
            if birth else None,
            "vet_due_date": due.isoformat() if due else None,
            "days_until_vet_due": (due - ref).days if due else None,
            "vet_due_overdue": bool(due and due < ref),
            "food_days_left": days_left,
            "food_runs_out_date": (ref + timedelta(
                days=int(days_left))).isoformat()
            if days_left is not None else None})
    role = "médico-veterinário nomeado decide vacina e tratamento"
    if problems:
        return _invalid("pet_care_preventive_schedule", problems, role)
    common = dict(
        today=ref.isoformat(), pets=parsed, pet_count=len(parsed),
        overdue_vet_dates=[p["pet_code"] for p in parsed
                           if p["vet_due_overdue"]],
        low_food=[p["pet_code"] for p in parsed
                  if p["food_days_left"] is not None
                  and p["food_days_left"] <= 7],
        checklist=["confirmar a data com a clínica veterinária",
                   "levar a carteirinha de vacinação",
                   "comprar ração antes de acabar o estoque calculado"],
        note="datas vieram do veterinário/dono; sem remédio, sem dose "
             "e sem diagnóstico daqui")
    return _gate("pet_care_preventive_schedule",
                 "agenda preventiva e estoque de ração em rascunho",
                 owner_approved=owner_approved, professional=role,
                 named=bool(professional),
                 pending_status="pending_named_professional", **common)


# ------------------------------------------------------------ music/art class
def music_art_class_schedule_plan(classes, owner_approved=False):
    """Weekly class grid with conflict, occupancy and fee-draft checks.

    A conflict is the same teacher or same room overlapping on the
    same weekday; over-capacity classes are flagged.  Any conflict
    keeps the plan red until the owner fixes the grid.  Fees are a
    draft total (students x owner's monthly fee), never a charge.
    """
    guard = _guard(classes)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "classes", classes)
    parsed = []
    for row in rows:
        code = _text_field(problems, "class_code", row.get("class_code"),
                           max_len=80)
        teacher = _text_field(problems, "teacher_code",
                              row.get("teacher_code"), max_len=80)
        room = _optional_text(problems, "room_code", row.get("room_code"),
                              max_len=80)
        weekday = _int_field(problems, "weekday", row.get("weekday"),
                             minimum=0, maximum=6)
        start = _time_minutes(problems, "start_time", row.get("start_time"))
        duration = _int_field(problems, "duration_min",
                              row.get("duration_min"),
                              minimum=1, maximum=720)
        students = _int_field(problems, "students", row.get("students", 0),
                              minimum=0, maximum=10000)
        capacity = _int_field(problems, "capacity", row.get("capacity"),
                              minimum=1, maximum=10000)
        fee = _money_field(problems, "fee_per_student_month",
                           row.get("fee_per_student_month", 0))
        if start is not None and start + duration > 24 * 60:
            problems.append("class_ends_after_midnight")
        if problems or start is None:
            continue
        parsed.append({
            "class_code": code, "teacher_code": teacher, "room_code": room,
            "weekday": weekday, "start_time": _clock(start),
            "end_time": _clock(start + duration), "_start": start,
            "_end": start + duration, "duration_min": duration,
            "students": students, "capacity": capacity,
            "occupancy_pct": round(students / capacity * 100, 2),
            "over_capacity": students > capacity,
            "monthly_fee_draft": round(students * fee, 2)})
    professional = "professor/coordenador da escola de música/arte"
    if problems:
        return _invalid("music_art_class_schedule", problems, professional)
    conflicts = []
    for i, a in enumerate(parsed):
        for b in parsed[i + 1:]:
            if a["weekday"] != b["weekday"]:
                continue
            if a["_start"] < b["_end"] and b["_start"] < a["_end"]:
                if a["teacher_code"] == b["teacher_code"]:
                    conflicts.append({"kind": "teacher_overlap",
                                      "classes": [a["class_code"],
                                                  b["class_code"]]})
                if a["room_code"] and a["room_code"] == b["room_code"]:
                    conflicts.append({"kind": "room_overlap",
                                      "classes": [a["class_code"],
                                                  b["class_code"]]})
    teacher_minutes = {}
    for row in parsed:
        teacher_minutes[row["teacher_code"]] = \
            teacher_minutes.get(row["teacher_code"], 0) + row["duration_min"]
    public = [{k: v for k, v in r.items() if not k.startswith("_")}
               for r in parsed]
    common = dict(
        classes=public, class_count=len(parsed), conflicts=conflicts,
        over_capacity_classes=[r["class_code"] for r in parsed
                               if r["over_capacity"]],
        weekly_minutes_by_teacher=teacher_minutes,
        total_students=sum(r["students"] for r in parsed),
        monthly_fee_draft_total=round(
            sum(r["monthly_fee_draft"] for r in parsed), 2),
        checklist=["conferir sala e instrumento/material de cada turma",
                   "avisar alunos só pelo canal da escola",
                   "mensalidade é rascunho; cobrança é da escola"],
        note="grade em rascunho; nada é reservado ou cobrado daqui")
    if conflicts:
        return _result("red", "music_art_class_schedule",
                       "há conflito de professor ou sala no mesmo "
                       "horário: ajustar a grade antes de divulgar",
                       professional=professional,
                       status="blocked_schedule_conflict", **common)
    return _yellow_or_green(
        "music_art_class_schedule",
        "grade de aulas sem conflito, em rascunho para conferir",
        owner_approved=owner_approved, professional=professional, **common)


# ------------------------------------------------------------------ sports
def amateur_sports_training_load_checklist_plan(
        sessions, professional_name=None, weekly_limit_minutes=None,
        owner_approved=False):
    """Training minutes/load points against a coach-set weekly limit.

    Load points = duration x the owner's 1-5 intensity scale.  This
    is arithmetic and a checklist only: no medical advice, no injury
    assessment; pain/injury fields are refused here and sent to the
    named coach/health professional.
    """
    guard = _guard(sessions, professional_name or "")
    if guard:
        return guard
    problems = []
    rows = _items(problems, "sessions", sessions)
    professional = _optional_text(problems, "professional_name",
                                  professional_name)
    limit = None
    if weekly_limit_minutes is not None:
        limit = _int_field(problems, "weekly_limit_minutes",
                           weekly_limit_minutes, minimum=1, maximum=10080)
    _forbidden_keys(problems, rows,
                    ("pain", "dor", "injury", "lesao", "lesão",
                     "diagnosis", "diagnostico", "diagnóstico"),
                    "pain_injury_not_accepted_here")
    parsed = []
    for row in rows:
        athlete = _text_field(problems, "athlete_code",
                              row.get("athlete_code"), max_len=80)
        when = _date_field(problems, "date", row.get("date"))
        duration = _int_field(problems, "duration_min",
                              row.get("duration_min"),
                              minimum=1, maximum=1440)
        intensity = _int_field(problems, "intensity_1_to_5",
                               row.get("intensity_1_to_5"),
                               minimum=1, maximum=5)
        if problems or when is None:
            continue
        parsed.append({"athlete_code": athlete, "date": when,
                       "duration_min": duration, "intensity": intensity,
                       "load_points": duration * intensity})
    role = "treinador/profissional de saúde nomeado decide a carga"
    if problems:
        return _invalid("amateur_sports_training_load", problems, role)
    athletes = {}
    for row in parsed:
        athletes.setdefault(row["athlete_code"], []).append(row)
    summary = []
    for code in sorted(athletes):
        rows_a = sorted(athletes[code], key=lambda r: r["date"])
        days = sorted({r["date"] for r in rows_a})
        longest = run = 1
        for prev, cur in zip(days, days[1:]):
            run = run + 1 if (cur - prev).days == 1 else 1
            longest = max(longest, run)
        minutes = sum(r["duration_min"] for r in rows_a)
        summary.append({
            "athlete_code": code, "sessions": len(rows_a),
            "total_minutes": minutes,
            "load_points": sum(r["load_points"] for r in rows_a),
            "training_days": len(days),
            "longest_consecutive_days": longest,
            "over_weekly_limit": bool(limit and minutes > limit)})
    common = dict(
        athletes=summary, athlete_count=len(summary),
        session_count=len(parsed), weekly_limit_minutes=limit,
        over_limit=[a["athlete_code"] for a in summary
                    if a["over_weekly_limit"]],
        checklist=["aquecer e alongar conforme orientação do treinador",
                   "água e descanso entre treinos",
                   "sentiu dor ou mal-estar: parar e procurar o "
                   "profissional nomeado, fora daqui"],
        note="só conta minutos e pontos da escala do dono; sem "
             "conselho médico e sem avaliar lesão")
    return _gate("amateur_sports_training_load",
                 "carga de treino calculada para o treinador nomeado "
                 "conferir e ajustar",
                 owner_approved=owner_approved, professional=role,
                 named=bool(professional),
                 pending_status="pending_named_professional", **common)


# ---------------------------------------------------------- elder transport
def elder_transport_companion_plan(appointment_date, appointment_time,
                                   travel_minutes, companion_name=None,
                                   return_travel_minutes=None,
                                   buffer_minutes=20,
                                   appointment_duration_minutes=60,
                                   transport_cost=0.0, food_cost=0.0,
                                   mobility_support=None,
                                   owner_approved=False):
    """Leave-by, return-home and companion-time plan for an outing.

    Leave-by = appointment - travel - owner's buffer.  The companion
    must be named; nobody is tracked, no vehicle is commanded and no
    ride is booked from here.
    """
    guard = _guard(companion_name or "", mobility_support)
    if guard:
        return guard
    problems = []
    when = _date_field(problems, "appointment_date", appointment_date)
    start = _time_minutes(problems, "appointment_time", appointment_time)
    travel = _int_field(problems, "travel_minutes", travel_minutes,
                        minimum=1, maximum=1440)
    back = travel
    if return_travel_minutes is not None:
        back = _int_field(problems, "return_travel_minutes",
                          return_travel_minutes, minimum=1, maximum=1440)
    buffer_m = _int_field(problems, "buffer_minutes", buffer_minutes,
                          minimum=0, maximum=720)
    duration = _int_field(problems, "appointment_duration_minutes",
                          appointment_duration_minutes,
                          minimum=1, maximum=1440)
    transport = _money_field(problems, "transport_cost", transport_cost)
    food = _money_field(problems, "food_cost", food_cost)
    companion = _optional_text(problems, "companion_name", companion_name)
    support = []
    if mobility_support is not None:
        if not isinstance(mobility_support, (list, tuple)) \
                or len(mobility_support) > 50:
            problems.append("mobility_support_invalid")
        else:
            for item in mobility_support:
                support.append(_text_field(problems, "mobility_support",
                                           item, max_len=120))
    role = "acompanhante nomeado; profissional do local para o atendimento"
    if problems or when is None or start is None:
        return _invalid("elder_transport_companion", problems, role)
    leave = start - travel - buffer_m
    home = start + duration + back
    common = dict(
        appointment_date=when.isoformat(),
        appointment_time=_clock(start), leave_by=_clock(leave),
        leave_previous_day=leave < 0,
        estimated_arrival=_clock(leave + buffer_m + travel),
        estimated_home=_clock(home), home_next_day=home >= 24 * 60,
        companion_total_minutes=home - leave,
        transport_cost=transport, food_cost=food,
        total_cost_draft=round(transport + food, 2),
        mobility_support=support,
        checklist=["documentos e cartão do plano/convênio, se houver",
                   "água, lanche leve e remédio de uso contínuo na bolsa",
                   "celular carregado do acompanhante",
                   "confirmar endereço e horário com o local"],
        note="plano de horários apenas: sem rastrear ninguém, sem "
             "comandar veículo e sem reservar corrida daqui")
    if when < date.today():
        return _result("red", "elder_transport_companion",
                       "data do compromisso já passou: escolher nova data",
                       professional=role, **common)
    return _gate("elder_transport_companion",
                 "horários de saída e volta em rascunho para o "
                 "acompanhante nomeado confirmar",
                 owner_approved=owner_approved, professional=role,
                 named=bool(companion),
                 pending_status="pending_named_companion", **common)


# -------------------------------------------------------------- market stall
def market_stall_stock_change_plan(items, change_float=None,
                                   cash_share_pct=50.0, today=None,
                                   owner_approved=False):
    """Feira/market-stall stock, margin and change-float draft.

    Expected revenue/cost/profit from the owner's expected units;
    shortage when expected units beat stock; expired perishables are
    blocked from sale.  Change reserve needed = expected cash sales
    x 10% (owner cash-share), compared with the counted float by
    denomination.  Nothing is sold or charged from here.
    """
    guard = _guard(items, change_float)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "items", items)
    float_rows = _items(problems, "change_float", change_float,
                        required=False) if change_float is not None else []
    cash_share = _bounded(problems, "cash_share_pct", cash_share_pct,
                          maximum=100.0)
    ref = _today(problems, today)
    parsed, expired = [], []
    for row in rows:
        name = _text_field(problems, "name", row.get("name"))
        stock = _int_field(problems, "stock_qty", row.get("stock_qty"),
                           minimum=0, maximum=1000000)
        price = _money_field(problems, "unit_price", row.get("unit_price"),
                             allow_zero=False)
        cost = _money_field(problems, "unit_cost", row.get("unit_cost", 0))
        expected = _int_field(problems, "expected_units_sold",
                              row.get("expected_units_sold", 0),
                              minimum=0, maximum=1000000)
        expiry = None
        if row.get("expiry_date") is not None:
            expiry = _date_field(problems, "expiry_date",
                                 row.get("expiry_date"))
        if problems:
            continue
        sold = min(expected, stock)
        if expiry is not None and expiry < ref:
            expired.append(name)
        parsed.append({
            "name": name, "stock_qty": stock, "unit_price": price,
            "unit_cost": cost, "expected_units_sold": expected,
            "shortage_units": max(expected - stock, 0),
            "leftover_units": stock - sold,
            "expected_revenue": round(sold * price, 2),
            "expected_cost": round(sold * cost, 2),
            "expected_profit": round(sold * (price - cost), 2),
            "margin_pct": round((price - cost) / price * 100, 2),
            "expiry_date": expiry.isoformat() if expiry else None})
    denominations, float_total, small_total = [], 0.0, 0.0
    for row in float_rows:
        denom = _money_field(problems, "denomination",
                             row.get("denomination"), allow_zero=False)
        count = _int_field(problems, "count", row.get("count"),
                           minimum=0, maximum=100000)
        if problems:
            continue
        subtotal = round(denom * count, 2)
        float_total = round(float_total + subtotal, 2)
        if denom <= 5:
            small_total = round(small_total + subtotal, 2)
        denominations.append({"denomination": denom, "count": count,
                              "subtotal": subtotal})
    professional = "feirante/dono da banca; vigilância sanitária p/ descarte"
    if problems:
        return _invalid("market_stall_stock_change", problems, professional)
    revenue = round(sum(r["expected_revenue"] for r in parsed), 2)
    cash_sales = round(revenue * cash_share / 100, 2)
    reserve_needed = round(cash_sales * 0.10, 2)
    common = dict(
        today=ref.isoformat(), items=parsed, item_count=len(parsed),
        expected_revenue=revenue,
        expected_cost=round(sum(r["expected_cost"] for r in parsed), 2),
        expected_profit=round(sum(r["expected_profit"] for r in parsed), 2),
        shortage_items=[r["name"] for r in parsed if r["shortage_units"]],
        expired_items=expired, denominations=denominations,
        change_float_total=float_total, small_change_total=small_total,
        expected_cash_sales=cash_sales,
        change_reserve_needed=reserve_needed,
        change_shortage=round(max(reserve_needed - float_total, 0), 2),
        checklist=["pesar e etiquetar preço por quilo/unidade",
                   "separar troco miúdo antes de abrir a banca",
                   "produto vencido não vai para a banca"],
        note="estimativa com números do feirante; vender e cobrar "
             "são atos dele, fora daqui")
    if expired:
        return _result("red", "market_stall_stock_change",
                       "há produto vencido: retirar da banca antes "
                       "de vender qualquer coisa",
                       professional=professional, **common)
    return _yellow_or_green(
        "market_stall_stock_change",
        "estoque, margem e troco em rascunho para o feirante conferir",
        owner_approved=owner_approved, professional=professional, **common)


# ----------------------------------------------------------- community event
def community_event_logistics_plan(event_code, expected_people,
                                   venue_capacity, volunteers,
                                   budget_limit, costs=None,
                                   supplies=None, start_time="10:00",
                                   duration_minutes=120,
                                   setup_minutes=60, cleanup_minutes=30,
                                   people_per_volunteer=25,
                                   owner_approved=False):
    """Neutral logistics for a church/community event (no content).

    Occupancy vs venue capacity, volunteers needed at the owner's
    ratio, cost total vs budget, supply quantities per person and
    setup/cleanup times.  Over-capacity is red.  Permits, booking
    and any religious/community content stay with the organisers.
    """
    guard = _guard(event_code, costs, supplies)
    if guard:
        return guard
    problems = []
    code = _text_field(problems, "event_code", event_code, max_len=80)
    people = _int_field(problems, "expected_people", expected_people,
                        minimum=1, maximum=1000000)
    capacity = _int_field(problems, "venue_capacity", venue_capacity,
                          minimum=1, maximum=1000000)
    vols = _int_field(problems, "volunteers", volunteers,
                      minimum=0, maximum=100000)
    budget = _money_field(problems, "budget_limit", budget_limit,
                          allow_zero=False)
    start = _time_minutes(problems, "start_time", start_time)
    duration = _int_field(problems, "duration_minutes", duration_minutes,
                          minimum=1, maximum=1440)
    setup = _int_field(problems, "setup_minutes", setup_minutes,
                       minimum=0, maximum=1440)
    cleanup = _int_field(problems, "cleanup_minutes", cleanup_minutes,
                         minimum=0, maximum=1440)
    ratio = _int_field(problems, "people_per_volunteer",
                       people_per_volunteer, minimum=1, maximum=10000)
    cost_rows = _items(problems, "costs", costs, required=False) \
        if costs is not None else []
    supply_rows = _items(problems, "supplies", supplies, required=False) \
        if supplies is not None else []
    parsed_costs = []
    for row in cost_rows:
        name = _text_field(problems, "cost_name", row.get("name"))
        amount = _money_field(problems, "cost_amount", row.get("amount"))
        if problems:
            continue
        parsed_costs.append({"name": name, "amount": amount})
    parsed_supplies = []
    for row in supply_rows:
        name = _text_field(problems, "supply_name", row.get("name"))
        per_person = _bounded(problems, "qty_per_person",
                              row.get("qty_per_person"), maximum=1000.0)
        stock = _bounded(problems, "stock_qty", row.get("stock_qty", 0),
                         maximum=1e6)
        if problems:
            continue
        needed = math.ceil(per_person * people) if per_person else 0
        parsed_supplies.append({
            "name": name, "qty_per_person": per_person,
            "needed_qty": needed, "stock_qty": stock,
            "shortage_qty": round(max(needed - stock, 0), 2)})
    professional = "organizadores e responsável pelo local; alvará com " \
                   "a autoridade local quando exigido"
    if problems or start is None:
        return _invalid("community_event_logistics", problems, professional)
    total_cost = round(sum(c["amount"] for c in parsed_costs), 2)
    vols_needed = math.ceil(people / ratio)
    common = dict(
        event_code=code, expected_people=people,
        venue_capacity=capacity,
        occupancy_pct=round(people / capacity * 100, 2),
        over_capacity=people > capacity, volunteers=vols,
        volunteers_needed=vols_needed,
        volunteers_missing=max(vols_needed - vols, 0),
        budget_limit=budget, costs=parsed_costs, total_cost=total_cost,
        over_budget=total_cost > budget,
        budget_gap=round(max(total_cost - budget, 0), 2),
        supplies=parsed_supplies,
        setup_start=_clock(start - setup), start_time=_clock(start),
        end_time=_clock(start + duration),
        cleanup_end=_clock(start + duration + cleanup),
        checklist=["confirmar capacidade e saídas do local",
                   "água, banheiros e acessibilidade para todos",
                   "alvará/permissão conferidos pelos organizadores",
                   "lista de voluntários com função de cada um"],
        note="só logística neutra: conteúdo, reserva do local e "
             "pagamentos são dos organizadores, fora daqui")
    if people > capacity:
        return _result("red", "community_event_logistics",
                       "público esperado acima da capacidade do local: "
                       "reduzir público ou trocar de local",
                       professional=professional,
                       status="blocked_over_capacity", **common)
    return _yellow_or_green(
        "community_event_logistics",
        "logística do evento em rascunho para os organizadores "
        "conferirem" + ("; custo acima do orçamento" if total_cost > budget
                        else ""),
        owner_approved=owner_approved, professional=professional, **common)


# ------------------------------------------------------------------- moving
def moving_household_inventory_plan(items, truck_capacity_m3,
                                    items_per_box=10,
                                    owner_approved=False):
    """Moving inventory: volume, weight, trips, fragile and boxes.

    Trips = ceil(total volume / truck capacity); boxes = ceil(items
    flagged needs_box / owner's items-per-box).  Heavy items (>50 kg)
    are flagged for two people or a professional mover.  Inventory
    codes are generated here; hiring and carrying stay with the owner.
    """
    guard = _guard(items)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "items", items)
    capacity = _bounded(problems, "truck_capacity_m3", truck_capacity_m3,
                        maximum=1000.0, allow_zero=False)
    per_box = _int_field(problems, "items_per_box", items_per_box,
                         minimum=1, maximum=1000)
    parsed = []
    for row in rows:
        name = _text_field(problems, "name", row.get("name"))
        room = _optional_text(problems, "room", row.get("room"),
                              max_len=60)
        qty = _int_field(problems, "qty", row.get("qty", 1),
                         minimum=1, maximum=100000)
        volume = _bounded(problems, "volume_m3_each",
                          row.get("volume_m3_each"), maximum=100.0)
        weight = _bounded(problems, "weight_kg_each",
                          row.get("weight_kg_each", 0), maximum=10000.0)
        fragile = _bool_field(problems, "fragile", row.get("fragile"))
        needs_box = _bool_field(problems, "needs_box",
                                row.get("needs_box"))
        value = _money_field(problems, "declared_value_each",
                             row.get("declared_value_each", 0))
        if problems:
            continue
        parsed.append({
            "name": name, "room": room, "qty": qty,
            "volume_m3_each": volume, "weight_kg_each": weight,
            "fragile": fragile, "needs_box": needs_box,
            "total_volume_m3": round(volume * qty, 3),
            "total_weight_kg": round(weight * qty, 2),
            "declared_value_total": round(value * qty, 2),
            "heavy_needs_two_people": weight > 50})
    professional = "dono da mudança; transportadora/montador para o pesado"
    if problems:
        return _invalid("moving_household_inventory", problems, professional)
    for index, row in enumerate(parsed, start=1):
        row["inventory_code"] = f"M-{index:03d}"
    total_volume = round(sum(r["total_volume_m3"] for r in parsed), 3)
    trips = max(math.ceil(total_volume / capacity), 1) if total_volume else 0
    box_items = sum(r["qty"] for r in parsed if r["needs_box"])
    common = dict(
        items=parsed, item_lines=len(parsed),
        total_units=sum(r["qty"] for r in parsed),
        total_volume_m3=total_volume,
        total_weight_kg=round(sum(r["total_weight_kg"] for r in parsed), 2),
        truck_capacity_m3=capacity, trips_needed=trips,
        last_trip_fill_pct=round(
            (total_volume - (trips - 1) * capacity) / capacity * 100, 2)
        if trips else 0.0,
        fragile_units=sum(r["qty"] for r in parsed if r["fragile"]),
        boxes_needed=math.ceil(box_items / per_box) if box_items else 0,
        heavy_items=[r["name"] for r in parsed
                     if r["heavy_needs_two_people"]],
        declared_value_total=round(
            sum(r["declared_value_total"] for r in parsed), 2),
        checklist=["etiquetar cada caixa com código e cômodo",
                   "frágil por cima, pesado por baixo no caminhão",
                   "conferir a lista na saída e na chegada",
                   "item pesado: duas pessoas ou transportadora"],
        note="inventário e contas em rascunho; contratar e carregar "
             "são atos do dono/transportadora")
    return _yellow_or_green(
        "moving_household_inventory",
        "inventário da mudança em rascunho para conferir caixa a caixa",
        owner_approved=owner_approved, professional=professional, **common)


# --------------------------------------------------------- blood donation
def blood_donation_campaign_logistics_plan(
        registered_donors, slots_per_hour, hours, professional_name=None,
        expected_show_pct=70.0, refreshment_stock=0, event_date=None,
        today=None, owner_approved=False):
    """Slot capacity and refreshment logistics for a donation drive.

    Capacity = slots/hour x hours; expected donors = registered x
    owner's show-rate.  Eligibility is never screened here: the named
    health team decides in person; no eligibility data is accepted
    here at all.  Nobody is messaged or booked from here.
    """
    guard = _guard(professional_name or "")
    if guard:
        return guard
    problems = []
    registered = _int_field(problems, "registered_donors",
                            registered_donors, minimum=0, maximum=1000000)
    per_hour = _int_field(problems, "slots_per_hour", slots_per_hour,
                          minimum=1, maximum=10000)
    hours = _bounded(problems, "hours", hours, maximum=24.0,
                     allow_zero=False)
    show_pct = _bounded(problems, "expected_show_pct", expected_show_pct,
                        maximum=100.0, allow_zero=False)
    stock = _int_field(problems, "refreshment_stock", refreshment_stock,
                       minimum=0, maximum=1000000)
    professional = _optional_text(problems, "professional_name",
                                  professional_name)
    ref = _today(problems, today)
    event = None
    if event_date is not None:
        event = _date_field(problems, "event_date", event_date)
    role = "equipe de saúde/hemocentro nomeada decide quem pode doar"
    if problems:
        return _invalid("blood_donation_campaign_logistics", problems, role)
    capacity = int(per_hour * hours)
    expected = math.ceil(registered * show_pct / 100) if registered else 0
    common = dict(
        event_date=event.isoformat() if event else None,
        registered_donors=registered, slots_per_hour=per_hour,
        hours=hours, slot_capacity=capacity, expected_donors=expected,
        waitlist_expected=max(expected - capacity, 0),
        free_slots_expected=max(capacity - expected, 0),
        refreshment_stock=stock,
        refreshment_shortage=max(expected - stock, 0),
        checklist=["equipe de saúde nomeada confirma local e horários",
                   "água e lanche para quem doar, conforme a equipe",
                   "fila por ordem de chegada/senha do hemocentro",
                   "quem pode doar decide a equipe, na hora, fora daqui"],
        note="só logística de vagas e lanche: sem triagem, sem "
             "diagnóstico e sem agendar ninguém daqui")
    if event is not None and event < ref:
        return _result("red", "blood_donation_campaign_logistics",
                       "data da campanha já passou: escolher nova data",
                       professional=role, **common)
    return _gate("blood_donation_campaign_logistics",
                 "vagas e logística em rascunho para a equipe de "
                 "saúde nomeada confirmar",
                 owner_approved=owner_approved, professional=role,
                 named=bool(professional),
                 pending_status="pending_named_professional", **common)


# ------------------------------------------------------------- tool library
def tool_library_repair_workshop_plan(tools, professional_name=None,
                                      today=None, owner_approved=False):
    """Tool-library availability, overdue loans and maintenance list.

    Counts available/on-loan/maintenance tools, overdue days from the
    owner's due dates and draft deposits.  Power tools require a
    named instructor/responsible person; no operating instructions
    for dangerous tools are given here.
    """
    guard = _guard(tools, professional_name or "")
    if guard:
        return guard
    problems = []
    rows = _items(problems, "tools", tools)
    professional = _optional_text(problems, "professional_name",
                                  professional_name)
    ref = _today(problems, today)
    parsed = []
    for row in rows:
        code = _text_field(problems, "tool_code", row.get("tool_code"),
                           max_len=80)
        condition = _text_field(problems, "condition",
                                row.get("condition", "ok"), max_len=40)
        if condition not in ("ok", "maintenance", "broken"):
            problems.append("condition_invalid")
        borrower = _optional_text(problems, "borrower_code",
                                  row.get("borrower_code"), max_len=80)
        due = None
        if row.get("loan_due_date") is not None:
            due = _date_field(problems, "loan_due_date",
                              row.get("loan_due_date"))
        power = _bool_field(problems, "power_tool", row.get("power_tool"))
        deposit = _money_field(problems, "deposit_draft",
                               row.get("deposit_draft", 0))
        if borrower and due is None and not problems:
            problems.append("loan_due_date_missing")
        if problems:
            continue
        overdue = max((ref - due).days, 0) if due and borrower else 0
        status = ("maintenance" if condition != "ok"
                  else "overdue" if overdue
                  else "on_loan" if borrower else "available")
        parsed.append({
            "tool_code": code, "condition": condition,
            "borrower_code": borrower or None,
            "loan_due_date": due.isoformat() if due else None,
            "days_overdue": overdue, "power_tool": power,
            "deposit_draft": deposit, "status": status})
    role = "responsável pela biblioteca de ferramentas; instrutor " \
           "nomeado para ferramenta elétrica"
    if problems:
        return _invalid("tool_library_repair_workshop", problems, role)
    has_power = any(r["power_tool"] for r in parsed)
    common = dict(
        today=ref.isoformat(), tools=parsed, tool_count=len(parsed),
        available_count=sum(1 for r in parsed
                            if r["status"] == "available"),
        on_loan_count=sum(1 for r in parsed if r["status"] == "on_loan"),
        overdue_tools=[r["tool_code"] for r in parsed
                       if r["status"] == "overdue"],
        maintenance_tools=[r["tool_code"] for r in parsed
                           if r["status"] == "maintenance"],
        deposits_draft_total=round(
            sum(r["deposit_draft"] for r in parsed if r["borrower_code"]), 2),
        checklist=["conferir a ferramenta na saída e na volta",
                   "ferramenta em manutenção não empresta",
                   "elétrica só com instrutor/responsável presente",
                   "caução é rascunho; cobrar/devolver é do responsável"],
        note="controle em rascunho: sem instrução de uso de ferramenta "
             "perigosa e sem cobrar ninguém daqui")
    return _gate("tool_library_repair_workshop",
                 "disponibilidade e atrasos em rascunho para o "
                 "responsável conferir",
                 owner_approved=owner_approved, professional=role,
                 named=bool(professional) or not has_power,
                 pending_status="pending_named_instructor", **common)


def deepening_next_catalog():
    """List the specific functions in this module (discovery only)."""
    areas = {
        "clinic_appointment_queue_checklist_plan": "clinic queue",
        "school_attendance_followup_draft": "school attendance",
        "library_lending_overdue_plan": "library lending",
        "recycling_collection_schedule_plan": "recycling",
        "home_water_energy_audit_plan": "home water/energy",
        "pet_care_preventive_schedule_plan": "pet care",
        "music_art_class_schedule_plan": "music/art classes",
        "amateur_sports_training_load_checklist_plan": "amateur sports",
        "elder_transport_companion_plan": "elder transport",
        "market_stall_stock_change_plan": "market stall/feira",
        "community_event_logistics_plan": "community event",
        "moving_household_inventory_plan": "moving/household",
        "blood_donation_campaign_logistics_plan": "blood donation drive",
        "tool_library_repair_workshop_plan": "tool library/repair",
    }
    names = list(areas)
    return _result("green", "deepening_next_catalog",
                   "funções específicas de aprofundamento (novas áreas); "
                   "todas só planejam, rascunham, conferem e alertam",
                   functions=names, function_count=len(names),
                   areas=areas)
