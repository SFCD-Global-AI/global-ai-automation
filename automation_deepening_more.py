"""More specific day-to-day deepening plans (tourism, construction
trades, beauty salon, food truck / meal prep, children, rural and
urban life, NGO/community, small industry, neighbourhood commerce,
domestic services, family farming, digital business, remote work).

Unlike the parameterized idea catalogues, every function here does one
concrete job with real arithmetic/checks on the owner's own numbers:
trip budgets, material estimates, appointment/no-show risk, prep
quantities, school-bag weight, water/feed stock days, commute leave-by
times, condo reserves, donation inventory per household, batch QC
defect rates, loyalty-card liability, service quotes, planting
calendars from owner-supplied dates, content/order drafts and focus
capacity.

Hard safety line (identical to ``automation_deepening``):
- Every function only plans, drafts, checks, alerts and records.
  ``executes``, ``sends``, ``spends``, ``deletes``, ``moves_robot``,
  ``tracks_people`` and ``execution_allowed`` are always False.
  Nothing here books, pays, messages, publishes, charges, operates a
  machine or follows a person (children included: no tracking, ever).
- Yellow means "needs the owner's explicit approval": without
  ``owner_approved=True`` (exactly True, not a truthy string) the
  result stays ``status="pending_owner_approval"`` and is not ready.
  Even approved, it is only a plan for the owner to carry out.  Where
  a named professional/guardian is required, approval alone is not
  enough: the plan stays yellow until that person is named.
- Construction estimates never give structural advice (beams, columns,
  slabs, foundations are blocked and sent to a named engineer);
  expired food/donations are never sold or distributed; NGOs get
  inventory only, never money handling; machine, health, legal and
  agronomy-adjacent plans name the responsible professional.
- Weapons, war, mass destruction and crime requests are refused,
  including disguised ones, via ``automation_deepening._guard``
  (which reuses ``automation_decision.robust_refusal_check``).
- Sensitive data (CPF, card, e-mail, phone) is masked in every output.
- Invalid input (NaN, infinity, booleans as numbers, negatives where
  they make no sense, wrong types, oversized text/lists) never
  crashes and never returns green: it returns red with the problems.

No network calls and no third-party dependencies.  All examples in
tests are synthetic; people, clients and suppliers are codes/roles.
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
    "trip_budget_itinerary_plan",
    "construction_material_estimate_plan",
    "salon_appointment_no_show_plan",
    "food_truck_prep_plan",
    "child_routine_school_bag_plan",
    "rural_water_feed_stock_plan",
    "urban_commute_plan",
    "condo_maintenance_reserve_plan",
    "ngo_donation_inventory_plan",
    "small_industry_batch_qc_plan",
    "neighborhood_commerce_loyalty_draft",
    "domestic_services_schedule_quote_draft",
    "family_farming_planting_calendar_plan",
    "digital_business_content_order_draft",
    "remote_work_focus_meeting_notes_plan",
    "deepening_more_catalog",
]


def _bounded_number(problems, name, value, *, minimum=0.0, maximum=1e6,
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
    minutes %= 24 * 60
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _optional_text(problems, name, value, *, max_len=120):
    if value is None:
        return ""
    if not isinstance(value, str) or len(value) > max_len:
        problems.append(f"{name}_invalid")
        return ""
    return value.strip()


def _professional_gate(action, detail, *, owner_approved, professional,
                       named, pending_status, **extra):
    """Yellow until the required person is named AND owner approved."""
    if not named:
        return _result("yellow", action, detail,
                       owner_approved=owner_approved,
                       professional=professional, approval_required=True,
                       status=pending_status, **extra)
    return _yellow_or_green(action, detail, owner_approved=owner_approved,
                            professional=professional, **extra)


# ---------------------------------------------------------------- tourism
def trip_budget_itinerary_plan(destination_code, travelers, days,
                               transport_total, lodging_per_night,
                               rooms=1, food_per_person_day=0.0,
                               activities=None, budget_limit=None,
                               departure_date=None, today=None,
                               owner_approved=False):
    """Trip budget + day-by-day itinerary checklist from owner prices.

    Arithmetic only: transport + lodging (nights = days - 1) + food +
    activities + 10% reserve, per person and against the owner's
    budget limit.  Booking, paying and messaging stay with the owner.
    """
    guard = _guard(destination_code, activities)
    if guard:
        return guard
    problems = []
    destination = _text_field(problems, "destination_code",
                              destination_code, max_len=80)
    travelers = _int_field(problems, "travelers", travelers, minimum=1,
                           maximum=50)
    days = _int_field(problems, "days", days, minimum=1, maximum=60)
    rooms = _int_field(problems, "rooms", rooms, minimum=1, maximum=50)
    transport = _money_field(problems, "transport_total", transport_total)
    lodging_rate = _money_field(problems, "lodging_per_night",
                                lodging_per_night)
    food_rate = _money_field(problems, "food_per_person_day",
                             food_per_person_day)
    budget = None
    if budget_limit is not None:
        budget = _money_field(problems, "budget_limit", budget_limit,
                              allow_zero=False)
    departure = None
    if departure_date is not None:
        departure = _date_field(problems, "departure_date", departure_date)
    ref = _today(problems, today)
    professional = "viajante/dono do orçamento; agência/hotel para reservar"
    activity_rows = []
    if activities is not None:
        activity_rows = _items(problems, "activities", activities,
                               required=False)
    parsed_activities = []
    for row in activity_rows:
        name = _text_field(problems, "activity_name", row.get("name"))
        cost = _money_field(problems, "activity_cost_per_person",
                            row.get("cost_per_person", 0))
        day = row.get("day")
        if day is not None:
            day = _int_field(problems, "activity_day", day, minimum=1,
                             maximum=60)
            if isinstance(days, int) and day > days:
                problems.append("activity_day_after_trip")
        if problems:
            continue
        parsed_activities.append({"name": name, "cost_per_person": cost,
                                  "day": day})
    if problems:
        return _invalid("trip_budget_itinerary", problems, professional)
    nights = max(days - 1, 0)
    lodging = round(lodging_rate * rooms * nights, 2)
    food = round(food_rate * travelers * days, 2)
    activities_total = round(
        sum(a["cost_per_person"] for a in parsed_activities) * travelers, 2)
    subtotal = round(transport + lodging + food + activities_total, 2)
    reserve = round(subtotal * 0.10, 2)
    total = round(subtotal + reserve, 2)
    itinerary = [{"day": d + 1, "activities": []} for d in range(days)]
    for index, activity in enumerate(parsed_activities):
        day = activity["day"] or (index % days) + 1
        itinerary[day - 1]["activities"].append(activity["name"])
    over = budget is not None and total > budget
    common = dict(
        destination_code=destination, travelers=travelers, days=days,
        nights=nights, transport_total=transport, lodging_total=lodging,
        food_total=food, activities_total=activities_total,
        subtotal=subtotal, reserve_10pct=reserve, total_estimate=total,
        per_person=round(total / travelers, 2), budget_limit=budget,
        over_budget=over,
        budget_gap=round(total - budget, 2) if over else 0.0,
        departure_date=departure.isoformat() if departure else None,
        itinerary=itinerary,
        checklist=["conferir documentos de todos os viajantes",
                   "confirmar reservas só nos canais oficiais",
                   "anotar endereço da hospedagem e telefones úteis",
                   "separar remédios de uso contínuo na bagagem de mão",
                   "avisar o banco sobre a viagem, se for usar cartão"],
        note="estimativa com preços informados pelo dono; reservar e "
             "pagar são atos do viajante, fora daqui")
    if departure is not None and departure < ref:
        return _result("red", "trip_budget_itinerary",
                       "data de partida já passou: escolher nova data",
                       professional=professional, **common)
    detail = ("orçamento e roteiro em rascunho; reservar e pagar é ato "
              "do viajante" + ("; total acima do orçamento definido"
                               if over else ""))
    return _yellow_or_green("trip_budget_itinerary", detail,
                            owner_approved=owner_approved,
                            professional=professional, **common)


# ------------------------------------------------------------- construction
_STRUCTURAL_TERMS = (
    "viga", "pilar", "laje", "fundacao", "fundação", "sapata",
    "estrutura", "structural", "beam", "column", "foundation", "slab",
    "muro de arrimo", "retaining wall",
)


def construction_material_estimate_plan(
        length_m, height_m, bricks_per_m2, openings_area_m2=0.0,
        brick_unit_price=0.0, mortar_bags_per_m2=0.0, mortar_bag_price=0.0,
        paint_liters_per_m2=0.0, paint_coats=1, waste_pct=10.0,
        task_description="parede de vedação", professional_name=None,
        owner_approved=False):
    """Material estimate for a non-structural wall + safety checklist.

    Net area (gross minus openings), bricks/mortar/paint with the
    owner's waste margin and unit prices.  Structural work (beams,
    columns, slabs, foundations) is blocked here and sent to a named
    engineer; this never gives structural advice or commands a site.
    """
    guard = _guard(task_description, professional_name or "")
    if guard:
        return guard
    problems = []
    length = _bounded_number(problems, "length_m", length_m,
                             maximum=1000, allow_zero=False)
    height = _bounded_number(problems, "height_m", height_m,
                             maximum=100, allow_zero=False)
    bricks_rate = _bounded_number(problems, "bricks_per_m2", bricks_per_m2,
                                  maximum=1000, allow_zero=False)
    openings = _bounded_number(problems, "openings_area_m2",
                               openings_area_m2, maximum=100000)
    brick_price = _money_field(problems, "brick_unit_price",
                               brick_unit_price)
    mortar_rate = _bounded_number(problems, "mortar_bags_per_m2",
                                  mortar_bags_per_m2, maximum=100)
    mortar_price = _money_field(problems, "mortar_bag_price",
                                mortar_bag_price)
    paint_rate = _bounded_number(problems, "paint_liters_per_m2",
                                 paint_liters_per_m2, maximum=100)
    coats = _int_field(problems, "paint_coats", paint_coats, minimum=1,
                       maximum=10)
    waste = _bounded_number(problems, "waste_pct", waste_pct, maximum=100)
    task = _optional_text(problems, "task_description", task_description,
                          max_len=200) or "parede de vedação"
    named = _optional_text(problems, "professional_name",
                           professional_name)
    professional = (named or "pedreiro/mestre de obras responsável "
                    "(nomear); engenheiro para qualquer parte estrutural")
    if problems:
        return _invalid("construction_material_estimate", problems,
                        professional)
    gross = round(length * height, 2)
    net = round(gross - openings, 2)
    if net <= 0:
        return _invalid("construction_material_estimate",
                        ["openings_cover_whole_wall"], professional)
    factor = 1 + waste / 100
    bricks = math.ceil(round(net * bricks_rate * factor, 9))
    mortar_bags = (math.ceil(round(net * mortar_rate * factor, 9))
                   if mortar_rate else 0)
    paint_liters = round(net * paint_rate * coats * factor, 2) \
        if paint_rate else 0.0
    materials_cost = round(bricks * brick_price
                           + mortar_bags * mortar_price, 2)
    common = dict(
        task_description=task, gross_area_m2=gross,
        openings_area_m2=openings, net_area_m2=net, waste_pct=waste,
        bricks_estimate=bricks, mortar_bags_estimate=mortar_bags,
        paint_liters_estimate=paint_liters, paint_coats=coats,
        materials_cost_estimate=materials_cost,
        safety_checklist=[
            "EPI de todos: capacete, luvas, óculos e calçado fechado",
            "andaime/escada firmes e conferidos pelo responsável",
            "desligar e sinalizar água/energia do trecho antes de furar",
            "área isolada para quem passa; material empilhado estável",
            "parar em chuva forte, vento ou qualquer trinca nova e "
            "chamar o profissional responsável"],
        note="estimativa de material com índices do dono; não é "
             "projeto estrutural nem ordem de obra")
    if any(term in task.casefold() for term in _STRUCTURAL_TERMS):
        return _result(
            "red", "construction_material_estimate",
            "parte estrutural não se estima aqui: contratar engenheiro "
            "responsável com projeto e ART/RRT antes de qualquer obra",
            professional="engenheiro civil responsável (nomear)",
            **common)
    return _professional_gate(
        "construction_material_estimate",
        "estimativa e lista de segurança em rascunho; comprar e "
        "executar são atos do dono com o profissional nomeado",
        owner_approved=owner_approved, professional=professional,
        named=bool(named), pending_status="pending_professional_name",
        **common)


# ------------------------------------------------------------------- salon
def salon_appointment_no_show_plan(appointments, owner_approved=False):
    """Salon day plan: overlaps, revenue at stake, no-show risk and
    reminder drafts (never sent).  Charging a deposit or fee is the
    owner's policy decision, outside this module."""
    guard = _guard(appointments)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "appointments", appointments)
    professional = "dono do salão; profissional que vai atender"
    parsed = []
    for row in rows:
        client = _text_field(problems, "client_code",
                             row.get("client_code"), max_len=60)
        service = _text_field(problems, "service", row.get("service"))
        start = _time_minutes(problems, "start", row.get("start"))
        duration = _int_field(problems, "duration_min",
                              row.get("duration_min"), minimum=5,
                              maximum=480)
        price = _money_field(problems, "price", row.get("price", 0))
        no_shows = _int_field(problems, "previous_no_shows",
                              row.get("previous_no_shows", 0),
                              maximum=100)
        confirmed = row.get("confirmed", False)
        if not isinstance(confirmed, bool):
            problems.append("confirmed_invalid")
            continue
        if problems or start is None:
            continue
        parsed.append({"client_code": client, "service": service,
                       "start": _clock(start), "start_min": start,
                       "end": _clock(start + duration),
                       "duration_min": duration, "price": price,
                       "previous_no_shows": no_shows,
                       "confirmed": confirmed})
    if problems:
        return _invalid("salon_appointment_no_show", problems,
                        professional)
    parsed.sort(key=lambda a: (a["start_min"], a["client_code"]))
    overlaps = []
    for first, second in zip(parsed, parsed[1:]):
        if first["start_min"] + first["duration_min"] > second["start_min"]:
            overlaps.append([first["client_code"], second["client_code"]])
    for appt in parsed:
        risk = ("alto" if appt["previous_no_shows"] >= 2 else
                "médio" if appt["previous_no_shows"] == 1
                and not appt["confirmed"] else "baixo")
        appt["no_show_risk"] = risk
        appt["reminder_draft"] = (
            f"Olá! Confirmando {appt['service']} às {appt['start']} "
            f"(rascunho, não enviado). Se precisar remarcar, avise com "
            f"antecedência, por favor.")
        del appt["start_min"]
    high_risk = [a["client_code"] for a in parsed
                 if a["no_show_risk"] == "alto"]
    common = dict(
        appointments=parsed, appointment_count=len(parsed),
        total_minutes=sum(a["duration_min"] for a in parsed),
        potential_revenue=round(sum(a["price"] for a in parsed), 2),
        overlaps=overlaps, high_risk_clients=high_risk,
        policy_draft=["confirmar na véspera, com mensagem do dono",
                      "tolerância de atraso definida e avisada antes",
                      "sinal só com política clara, combinada antes e "
                      "permitida; cobrar é ato do dono, fora daqui",
                      "lista de espera para encaixar cancelamento"],
        note="lembretes são rascunho; enviar, cobrar ou cancelar é "
             "ato do dono do salão")
    if overlaps:
        return _result("red", "salon_appointment_no_show",
                       "horários sobrepostos: remarcar antes de "
                       "confirmar com os clientes",
                       professional=professional, **common)
    return _yellow_or_green(
        "salon_appointment_no_show",
        "agenda do dia e lembretes em rascunho; confirmar com cada "
        "cliente é ato do dono", owner_approved=owner_approved,
        professional=professional, **common)


# -------------------------------------------------------------- food truck
def food_truck_prep_plan(expected_customers, menu_items, today=None,
                         owner_approved=False):
    """Food-truck / meal-prep quantities + hygiene checklist.

    Needed = ceil(customers x qty per customer); prep = needed minus
    stock on hand.  Expired stock is flagged red and never prepped
    for sale.  Buying, cooking and selling stay with the owner.
    """
    guard = _guard(menu_items)
    if guard:
        return guard
    problems = []
    customers = _int_field(problems, "expected_customers",
                           expected_customers, minimum=1, maximum=100000)
    rows = _items(problems, "menu_items", menu_items)
    ref = _today(problems, today)
    professional = ("dono do food truck; vigilância sanitária local "
                    "para regras de manipulação")
    plan, expired = [], []
    for row in rows:
        name = _text_field(problems, "name", row.get("name"))
        per_customer = _bounded_number(
            problems, "qty_per_customer", row.get("qty_per_customer"),
            maximum=100, allow_zero=False)
        unit_cost = _money_field(problems, "unit_cost",
                                 row.get("unit_cost", 0))
        stock = _bounded_number(problems, "current_stock_qty",
                                row.get("current_stock_qty", 0),
                                maximum=1e6)
        unit = _optional_text(problems, "unit", row.get("unit", "unidade"),
                              max_len=40) or "unidade"
        expiry = None
        if row.get("expiry_date") is not None:
            expiry = _date_field(problems, "expiry_date",
                                 row.get("expiry_date"))
        if problems:
            continue
        needed = math.ceil(round(customers * per_customer, 9))
        is_expired = expiry is not None and expiry < ref and stock > 0
        if is_expired:
            expired.append(name)
        prep = 0 if is_expired else max(0, math.ceil(needed - stock))
        plan.append({"name": name, "unit": unit, "needed_qty": needed,
                     "current_stock_qty": stock, "prep_or_buy_qty": prep,
                     "unit_cost": unit_cost,
                     "prep_cost": round(prep * unit_cost, 2),
                     "expiry_date": expiry.isoformat() if expiry else None,
                     "action": ("vencido: descartar, nunca vender"
                                if is_expired else
                                "preparar/comprar a diferença"
                                if prep else "estoque cobre o dia")})
    if problems:
        return _invalid("food_truck_prep", problems, professional)
    common = dict(
        expected_customers=customers, plan=plan, expired_items=expired,
        total_prep_cost=round(sum(p["prep_cost"] for p in plan), 2),
        hygiene_checklist=[
            "lavar as mãos ao chegar, a cada troca de tarefa e após "
            "mexer com dinheiro",
            "separar cru de pronto; tábuas e facas diferentes",
            "conferir termômetro da geladeira/freezer e anotar",
            "etiquetar preparo com data e hora; primeiro que vence, "
            "primeiro que sai",
            "vencido ou com cheiro/aparência estranhos: descartar, "
            "nunca vender",
            "perguntar alergia antes de servir; não garantir prato "
            "seguro sem certeza dos ingredientes"],
        note="quantidades estimadas pelo movimento esperado; comprar, "
             "cozinhar e vender são atos do dono")
    if expired:
        return _result("red", "food_truck_prep",
                       "há ingrediente vencido em estoque: descartar "
                       "antes de preparar qualquer coisa",
                       professional=professional, **common)
    return _yellow_or_green(
        "food_truck_prep",
        "plano de preparo em rascunho; conferir estoque e validade na "
        "mão antes de comprar ou cozinhar",
        owner_approved=owner_approved, professional=professional,
        **common)


# ---------------------------------------------------------------- children
def child_routine_school_bag_plan(child_code, guardian_name=None,
                                  school_items=None, routine_steps=None,
                                  bag_weight_limit_kg=None,
                                  owner_approved=False):
    """Child routine + school-bag checklist for the named guardian.

    Totals routine minutes and bag weight, lists what is not packed.
    No tracking of the child, no messages to the school, no location:
    the guardian named here is who checks and decides.
    """
    guard = _guard(child_code, guardian_name or "", school_items,
                   routine_steps)
    if guard:
        return guard
    problems = []
    child = _text_field(problems, "child_code", child_code, max_len=60)
    guardian = _optional_text(problems, "guardian_name", guardian_name)
    limit = None
    if bag_weight_limit_kg is not None:
        limit = _bounded_number(problems, "bag_weight_limit_kg",
                                bag_weight_limit_kg, maximum=100,
                                allow_zero=False)
    item_rows = _items(problems, "school_items", school_items,
                       required=False) if school_items is not None else []
    step_rows = _items(problems, "routine_steps", routine_steps,
                       required=False) if routine_steps is not None else []
    if school_items is None and routine_steps is None:
        problems.append("school_items_or_routine_steps_required")
    professional = (guardian or "responsável pela criança (nomear); "
                    "escola/pediatra para dúvidas")
    items, missing, bag_weight = [], [], 0.0
    for row in item_rows:
        name = _text_field(problems, "item_name", row.get("name"))
        qty = _int_field(problems, "qty", row.get("qty", 1), minimum=1,
                         maximum=100)
        packed = row.get("packed", False)
        weight = _bounded_number(problems, "weight_kg",
                                 row.get("weight_kg", 0), maximum=50)
        if not isinstance(packed, bool):
            problems.append("packed_invalid")
            continue
        if problems:
            continue
        bag_weight = round(bag_weight + qty * weight, 2)
        items.append({"name": name, "qty": qty, "packed": packed,
                      "weight_kg": weight})
        if not packed:
            missing.append(name)
    steps = []
    for row in step_rows:
        name = _text_field(problems, "step_name", row.get("name"))
        minutes = _int_field(problems, "minutes", row.get("minutes"),
                             minimum=1, maximum=600)
        if problems:
            continue
        steps.append({"name": name, "minutes": minutes})
    if problems:
        return _invalid("child_routine_school_bag", problems, professional)
    over_limit = limit is not None and bag_weight > limit
    common = dict(
        child_code=child, school_items=items, missing_items=missing,
        routine_steps=steps,
        routine_total_minutes=sum(s["minutes"] for s in steps),
        bag_weight_kg=bag_weight, bag_weight_limit_kg=limit,
        bag_over_limit=over_limit,
        checklist=["conferir a mochila junto com a criança, na véspera",
                   "garrafa de água e lanche combinados com o responsável",
                   "uniforme e calçado separados",
                   "recado da escola lido pelo responsável"],
        note="sem rastreamento da criança e sem mensagem para a "
             "escola: quem confere e decide é o responsável nomeado")
    if not guardian:
        return _result("yellow", "child_routine_school_bag",
                       "nomear o responsável pela criança antes de "
                       "usar a lista", owner_approved=owner_approved,
                       professional=professional, approval_required=True,
                       status="pending_guardian_name", **common)
    if missing or over_limit:
        return _result("yellow", "child_routine_school_bag",
                       "falta item na mochila ou peso acima do limite "
                       "do responsável: ajustar antes de sair",
                       owner_approved=owner_approved,
                       professional=professional, approval_required=True,
                       status="pending_bag_fix", **common)
    return _yellow_or_green(
        "child_routine_school_bag",
        "rotina e mochila conferidas em rascunho para o responsável",
        owner_approved=owner_approved, professional=professional,
        **common)


# -------------------------------------------------------------------- rural
def rural_water_feed_stock_plan(animals, days=7, people=0,
                                water_per_person_liters_day=0.0,
                                current_water_liters=0.0,
                                current_feed_kg=0.0, owner_approved=False):
    """Rural water/feed stock plan: daily use, stock days, shortages.

    Animal rates come from the owner; nothing is bought, pumped or
    fed from here, and animal-health questions go to a veterinarian.
    """
    guard = _guard(animals)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "animals", animals)
    days = _int_field(problems, "days", days, minimum=1, maximum=365)
    people = _int_field(problems, "people", people, maximum=1000)
    per_person = _bounded_number(
        problems, "water_per_person_liters_day",
        water_per_person_liters_day, maximum=10000)
    water_stock = _bounded_number(problems, "current_water_liters",
                                  current_water_liters, maximum=1e9)
    feed_stock = _bounded_number(problems, "current_feed_kg",
                                 current_feed_kg, maximum=1e9)
    professional = ("dono do sítio; veterinário/zootecnista para saúde e "
                    "ração dos animais")
    parsed = []
    for row in rows:
        species = _text_field(problems, "species", row.get("species"))
        count = _int_field(problems, "count", row.get("count"), minimum=1,
                           maximum=1000000)
        water_rate = _bounded_number(
            problems, "water_liters_per_day",
            row.get("water_liters_per_day", 0), maximum=10000)
        feed_rate = _bounded_number(problems, "feed_kg_per_day",
                                    row.get("feed_kg_per_day", 0),
                                    maximum=1000)
        if problems:
            continue
        parsed.append({"species": species, "count": count,
                       "water_liters_day": round(count * water_rate, 2),
                       "feed_kg_day": round(count * feed_rate, 2)})
    if problems:
        return _invalid("rural_water_feed_stock", problems, professional)
    daily_water = round(sum(p["water_liters_day"] for p in parsed)
                        + people * per_person, 2)
    daily_feed = round(sum(p["feed_kg_day"] for p in parsed), 2)
    water_needed = round(daily_water * days, 2)
    feed_needed = round(daily_feed * days, 2)
    common = dict(
        animals=parsed, days=days, people=people,
        daily_water_liters=daily_water, daily_feed_kg=daily_feed,
        water_needed_liters=water_needed, feed_needed_kg=feed_needed,
        current_water_liters=water_stock, current_feed_kg=feed_stock,
        water_shortage_liters=round(max(0.0, water_needed - water_stock), 2),
        feed_shortage_kg=round(max(0.0, feed_needed - feed_stock), 2),
        water_stock_days=(round(water_stock / daily_water, 1)
                          if daily_water else None),
        feed_stock_days=(round(feed_stock / daily_feed, 1)
                         if daily_feed else None),
        checklist=["conferir nível da caixa/cisterna na mão",
                   "ração guardada seca, fechada e longe de veneno",
                   "água limpa e cocho lavado; animal doente, chamar "
                   "o veterinário"],
        note="consumo estimado com taxas do dono; comprar, bombear e "
             "alimentar são atos do dono")
    return _yellow_or_green(
        "rural_water_feed_stock",
        "plano de estoque em rascunho; conferir níveis reais antes de "
        "comprar", owner_approved=owner_approved,
        professional=professional, **common)


# -------------------------------------------------------------------- urban
def urban_commute_plan(legs, arrival_time="08:00", buffer_minutes=10,
                       days_per_week=5, weeks_per_month=4.0,
                       owner_approved=False):
    """Commute plan: total time/cost, leave-by clock, monthly totals.

    Legs are the owner's own estimates; nobody is tracked and no
    ticket/pass is bought here.
    """
    guard = _guard(legs, arrival_time)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "legs", legs)
    arrival = _time_minutes(problems, "arrival_time", arrival_time)
    buffer_m = _int_field(problems, "buffer_minutes", buffer_minutes,
                          maximum=240)
    days_week = _int_field(problems, "days_per_week", days_per_week,
                           minimum=1, maximum=7)
    weeks = _bounded_number(problems, "weeks_per_month", weeks_per_month,
                            maximum=5, allow_zero=False)
    professional = "próprio viajante; empresa de transporte para horários"
    parsed = []
    for row in rows:
        mode = _text_field(problems, "mode", row.get("mode"), max_len=60)
        minutes = _int_field(problems, "minutes", row.get("minutes"),
                             minimum=1, maximum=1440)
        cost = _money_field(problems, "cost", row.get("cost", 0))
        if problems:
            continue
        parsed.append({"mode": mode, "minutes": minutes, "cost": cost})
    if problems or arrival is None:
        return _invalid("urban_commute", problems, professional)
    total_minutes = sum(p["minutes"] for p in parsed)
    total_cost = round(sum(p["cost"] for p in parsed), 2)
    leave_by = arrival - total_minutes - buffer_m
    trips_month = days_week * weeks
    common = dict(
        legs=parsed, arrival_time=_clock(arrival),
        buffer_minutes=buffer_m, total_minutes_one_way=total_minutes,
        cost_one_way=total_cost, leave_by=_clock(leave_by),
        leaves_previous_day=leave_by < 0,
        monthly_cost_round_trip=round(total_cost * 2 * trips_month, 2),
        monthly_hours_round_trip=round(
            total_minutes * 2 * trips_month / 60, 1),
        checklist=["conferir horário oficial do transporte no dia",
                   "plano B para atraso: rota ou horário alternativo",
                   "documento/cartão de transporte separado na véspera"],
        note="tempos e custos estimados pelo dono; sem rastreamento "
             "e sem compra de passagem aqui")
    return _yellow_or_green(
        "urban_commute",
        "plano de deslocamento em rascunho para o viajante conferir",
        owner_approved=owner_approved, professional=professional,
        **common)


def condo_maintenance_reserve_plan(items, units, current_reserve=0.0,
                                   owner_approved=False):
    """Condo maintenance reserve: per-unit share and monthly saving
    needed so each planned repair is funded by its due month.
    Decisions and spending belong to the síndico/assembly."""
    guard = _guard(items)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "items", items)
    units = _int_field(problems, "units", units, minimum=1, maximum=100000)
    reserve = _money_field(problems, "current_reserve", current_reserve)
    professional = ("síndico/administradora do condomínio; engenheiro "
                    "para obra estrutural")
    parsed = []
    for row in rows:
        name = _text_field(problems, "name", row.get("name"))
        cost = _money_field(problems, "estimated_cost",
                            row.get("estimated_cost"), allow_zero=False)
        due = _int_field(problems, "due_in_months",
                         row.get("due_in_months"), minimum=1, maximum=240)
        if problems:
            continue
        parsed.append({"name": name, "estimated_cost": cost,
                       "due_in_months": due,
                       "monthly_saving_needed": round(cost / due, 2),
                       "cost_per_unit": round(cost / units, 2)})
    if problems:
        return _invalid("condo_maintenance_reserve", problems, professional)
    parsed.sort(key=lambda i: (i["due_in_months"], i["name"].casefold()))
    total = round(sum(i["estimated_cost"] for i in parsed), 2)
    monthly = round(sum(i["monthly_saving_needed"] for i in parsed), 2)
    common = dict(
        items=parsed, units=units, total_estimated=total,
        current_reserve=reserve,
        reserve_coverage_pct=round(reserve / total * 100, 1) if total else 0,
        shortfall=round(max(0.0, total - reserve), 2),
        monthly_saving_total=monthly,
        monthly_saving_per_unit=round(monthly / units, 2),
        checklist=["orçamentos por escrito de mais de uma empresa",
                   "aprovação em assembleia conforme a convenção",
                   "prestação de contas com notas para os moradores"],
        note="simulação de reserva; contratar e gastar são atos do "
             "síndico/assembleia, fora daqui")
    return _yellow_or_green(
        "condo_maintenance_reserve",
        "simulação de reserva em rascunho para síndico e moradores "
        "decidirem", owner_approved=owner_approved,
        professional=professional, **common)


# ---------------------------------------------------------------------- NGO
_MONEY_TERMS = ("dinheiro", "cash", "pix", "money", "doacao em valor",
                "doação em valor")


def ngo_donation_inventory_plan(donations, households=1, today=None,
                                owner_approved=False):
    """NGO/community donation inventory (goods only, never money).

    Totals by category, quantity per household and a distribution
    draft.  Expired goods are red and never distributed; cash/Pix
    entries are blocked — money belongs in the NGO's own accounts
    with its treasurer/accountant, not in this plan.
    """
    guard = _guard(donations)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "donations", donations)
    households = _int_field(problems, "households", households, minimum=1,
                            maximum=1000000)
    ref = _today(problems, today)
    professional = ("coordenador da ONG/comunidade; tesoureiro/contador "
                    "para qualquer dinheiro, fora daqui")
    parsed, expired, money_entries = [], [], []
    for row in rows:
        item = _text_field(problems, "item", row.get("item"))
        category = _text_field(problems, "category", row.get("category"),
                               max_len=60)
        qty = _int_field(problems, "qty", row.get("qty"), minimum=1,
                         maximum=1000000)
        expiry = None
        if row.get("expiry_date") is not None:
            expiry = _date_field(problems, "expiry_date",
                                 row.get("expiry_date"))
        if problems:
            continue
        low = f"{item} {category}".casefold()
        if any(term in low for term in _MONEY_TERMS):
            money_entries.append(item)
        is_expired = expiry is not None and expiry < ref
        if is_expired:
            expired.append(item)
        parsed.append({"item": item, "category": category, "qty": qty,
                       "expiry_date": expiry.isoformat() if expiry else None,
                       "per_household": round(qty / households, 2),
                       "expired": is_expired})
    if problems:
        return _invalid("ngo_donation_inventory", problems, professional)
    by_category = {}
    for entry in parsed:
        if not entry["expired"]:
            by_category[entry["category"]] = \
                by_category.get(entry["category"], 0) + entry["qty"]
    common = dict(
        donations=parsed, households=households,
        totals_by_category=by_category, expired_items=expired,
        money_entries_blocked=money_entries,
        distribution_draft=[
            f"{e['item']}: {e['per_household']} por família "
            f"({households} famílias) — rascunho"
            for e in parsed if not e["expired"]],
        checklist=["conferir validade e estado de cada item na mão",
                   "registrar entrada e saída com data e responsável",
                   "critério de distribuição claro e igual para todos",
                   "dinheiro só na conta da ONG, com recibo e contador"],
        note="inventário de bens doados; nenhum dinheiro é recebido, "
             "guardado ou distribuído aqui")
    if money_entries:
        return _result("red", "ngo_donation_inventory",
                       "doação em dinheiro não entra neste inventário: "
                       "registrar na conta da ONG com o tesoureiro",
                       professional=professional, **common)
    if expired:
        return _result("red", "ngo_donation_inventory",
                       "há item vencido: retirar e descartar, nunca "
                       "distribuir", professional=professional, **common)
    return _yellow_or_green(
        "ngo_donation_inventory",
        "inventário e rascunho de distribuição prontos; distribuir é "
        "ato da coordenação", owner_approved=owner_approved,
        professional=professional, **common)


# ------------------------------------------------------------ small industry
def small_industry_batch_qc_plan(product_code, batch_size,
                                 material_per_unit_kg, material_stock_kg,
                                 inspected, defects, machine_code="",
                                 professional_name=None,
                                 max_defect_rate_pct=5.0,
                                 owner_approved=False):
    """Small-industry batch + QC plan: material needed/shortage,
    defect rate from the owner's sample, suggested sample size and a
    machine-safety checklist.  No machine is operated here; setup,
    guarding and lockout belong to the named trained professional."""
    guard = _guard(product_code, machine_code, professional_name or "")
    if guard:
        return guard
    problems = []
    product = _text_field(problems, "product_code", product_code,
                          max_len=80)
    machine = _optional_text(problems, "machine_code", machine_code,
                             max_len=60)
    named = _optional_text(problems, "professional_name", professional_name)
    batch = _int_field(problems, "batch_size", batch_size, minimum=1,
                       maximum=10000000)
    per_unit = _bounded_number(problems, "material_per_unit_kg",
                               material_per_unit_kg, maximum=10000,
                               allow_zero=False)
    stock = _bounded_number(problems, "material_stock_kg",
                            material_stock_kg, maximum=1e9)
    inspected = _int_field(problems, "inspected", inspected, minimum=1,
                           maximum=10000000)
    defects = _int_field(problems, "defects", defects, maximum=10000000)
    max_rate = _bounded_number(problems, "max_defect_rate_pct",
                               max_defect_rate_pct, maximum=100)
    professional = (named or "responsável de produção/segurança do "
                    "trabalho (nomear)")
    if not problems and defects > inspected:
        problems.append("defects_above_inspected")
    if not problems and inspected > batch:
        problems.append("inspected_above_batch")
    if problems:
        return _invalid("small_industry_batch_qc", problems, professional)
    needed = round(batch * per_unit, 2)
    defect_rate = round(defects / inspected * 100, 2)
    suggested_sample = min(batch, max(5, math.ceil(math.sqrt(batch))))
    common = dict(
        product_code=product, machine_code=machine, batch_size=batch,
        material_needed_kg=needed, material_stock_kg=stock,
        material_shortage_kg=round(max(0.0, needed - stock), 2),
        inspected=inspected, defects=defects,
        defect_rate_pct=defect_rate, max_defect_rate_pct=max_rate,
        estimated_good_units=round(batch * (1 - defect_rate / 100)),
        suggested_sample_size=suggested_sample,
        sample_below_suggested=inspected < suggested_sample,
        safety_checklist=[
            "proteções da máquina no lugar, conferidas pelo responsável",
            "EPI certo para a tarefa; nada de roupa/cabelo solto",
            "desligamento e bloqueio só por pessoa treinada e autorizada",
            "peça defeituosa separada e identificada, fora do lote bom",
            "parar e chamar o responsável em ruído, cheiro ou "
            "vibração estranhos"],
        note="plano de lote e qualidade; operar máquina, comprar "
             "material e liberar lote são atos do responsável nomeado")
    if defect_rate > max_rate:
        return _result("red", "small_industry_batch_qc",
                       "taxa de defeito acima do limite do dono: parar "
                       "o lote e revisar causa com o responsável antes "
                       "de vender qualquer peça",
                       professional=professional, **common)
    return _professional_gate(
        "small_industry_batch_qc",
        "plano de lote/QC em rascunho; produzir e liberar são atos do "
        "responsável nomeado", owner_approved=owner_approved,
        professional=professional, named=bool(named),
        pending_status="pending_professional_name", **common)


# ------------------------------------------------------- neighbourhood shop
def neighborhood_commerce_loyalty_draft(shop_code, purchases_required,
                                        reward_description, average_ticket,
                                        reward_cost, expected_customers=0,
                                        owner_approved=False):
    """Loyalty-card draft for a neighbourhood shop: revenue per
    completed card, reward cost share and maximum liability if every
    expected customer completes a card.  Draft only — printing,
    publishing and collecting customer data stay with the owner."""
    guard = _guard(shop_code, reward_description)
    if guard:
        return guard
    problems = []
    shop = _text_field(problems, "shop_code", shop_code, max_len=80)
    purchases = _int_field(problems, "purchases_required",
                           purchases_required, minimum=2, maximum=100)
    reward = _text_field(problems, "reward_description", reward_description)
    ticket = _money_field(problems, "average_ticket", average_ticket,
                          allow_zero=False)
    reward_cost = _money_field(problems, "reward_cost", reward_cost)
    customers = _int_field(problems, "expected_customers",
                           expected_customers, maximum=1000000)
    professional = "dono da loja; contador para custo e imposto"
    if problems:
        return _invalid("neighborhood_commerce_loyalty", problems,
                        professional)
    revenue_per_card = round(purchases * ticket, 2)
    common = dict(
        shop_code=shop, purchases_required=purchases,
        reward_description=reward, average_ticket=ticket,
        reward_cost=reward_cost,
        revenue_per_completed_card=revenue_per_card,
        reward_cost_pct_of_revenue=round(
            reward_cost / revenue_per_card * 100, 1),
        reward_above_revenue=reward_cost >= revenue_per_card,
        expected_customers=customers,
        max_liability_if_all_complete=round(customers * reward_cost, 2),
        card_draft_text=(
            f"{shop}: a cada compra, 1 carimbo. Com {purchases} "
            f"carimbos, você ganha {reward}. Regras e validade "
            f"definidas pela loja (rascunho, não publicado)."),
        rules_checklist=[
            "validade e o que conta como compra escritos no cartão",
            "um carimbo por compra, sem exigir dado pessoal desnecessário",
            "guardar reserva para os prêmios prometidos",
            "não prometer o que o estoque não cobre"],
        note="rascunho de fidelidade; imprimir, publicar e premiar "
             "são atos do dono")
    return _yellow_or_green(
        "neighborhood_commerce_loyalty",
        "rascunho de cartão fidelidade pronto; conferir custo do "
        "prêmio antes de imprimir"
        + ("; prêmio custa mais que a receita do cartão completo"
           if common["reward_above_revenue"] else ""),
        owner_approved=owner_approved, professional=professional,
        **common)


# ---------------------------------------------------------- domestic services
def domestic_services_schedule_quote_draft(services, client_code="cliente_1",
                                           travel_cost=0.0,
                                           supplies_cost=0.0,
                                           discount_pct=0.0,
                                           owner_approved=False):
    """Domestic-services schedule + quote draft: hours, per-service
    totals, travel/supplies, capped discount and final total.
    Sending the quote, agreeing terms and paying are owner/client
    acts; labour rights questions go to a named professional."""
    guard = _guard(services, client_code)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "services", services)
    client = _text_field(problems, "client_code", client_code, max_len=60)
    travel = _money_field(problems, "travel_cost", travel_cost)
    supplies = _money_field(problems, "supplies_cost", supplies_cost)
    discount = _bounded_number(problems, "discount_pct", discount_pct,
                               maximum=50)
    professional = ("profissional que vai executar; contador/advogado "
                    "trabalhista para registro e direitos")
    parsed = []
    for row in rows:
        name = _text_field(problems, "service", row.get("service"))
        hours = _bounded_number(problems, "hours", row.get("hours"),
                                maximum=24, allow_zero=False)
        rate = _money_field(problems, "rate_per_hour",
                            row.get("rate_per_hour"))
        day = _optional_text(problems, "scheduled_day",
                             row.get("scheduled_day", ""), max_len=40)
        if problems:
            continue
        parsed.append({"service": name, "hours": hours,
                       "rate_per_hour": rate, "scheduled_day": day,
                       "line_total": round(hours * rate, 2)})
    if problems:
        return _invalid("domestic_services_quote", problems, professional)
    subtotal = round(sum(p["line_total"] for p in parsed)
                     + travel + supplies, 2)
    discount_value = round(subtotal * discount / 100, 2)
    total = round(subtotal - discount_value, 2)
    total_hours = round(sum(p["hours"] for p in parsed), 2)
    lines = [f"- {p['service']}: {p['hours']}h x "
             f"R$ {p['rate_per_hour']:.2f} = R$ {p['line_total']:.2f}"
             for p in parsed]
    common = dict(
        client_code=client, services=parsed, total_hours=total_hours,
        travel_cost=travel, supplies_cost=supplies, subtotal=subtotal,
        discount_pct=discount, discount_value=discount_value,
        total=total, long_day_warning=total_hours > 12,
        quote_draft_text=(
            "Orçamento (rascunho, não enviado):\n" + "\n".join(lines)
            + f"\nDeslocamento: R$ {travel:.2f}; materiais: "
              f"R$ {supplies:.2f}\nTotal: R$ {total:.2f}"),
        checklist=["combinar dia, horário, tarefas e o que está fora",
                   "pausas, alimentação e transporte combinados antes",
                   "pagamento e registro conforme a lei, com ajuda "
                   "profissional se houver dúvida",
                   "produto de limpeza: ler o rótulo e ventilar o local"],
        note="rascunho de orçamento; enviar, fechar e pagar são atos "
             "das pessoas envolvidas")
    return _yellow_or_green(
        "domestic_services_quote",
        "agenda e orçamento em rascunho; conferir horas e direitos "
        "antes de enviar" + ("; jornada longa: rever pausas e limite"
                             if common["long_day_warning"] else ""),
        owner_approved=owner_approved, professional=professional,
        **common)


# ------------------------------------------------------------ family farming
def family_farming_planting_calendar_plan(crops, today=None,
                                          owner_approved=False):
    """Planting calendar from owner-supplied dates and cycle lengths.

    Harvest date = planting date + owner cycle days; seed needed =
    area x owner seed rate, against seed stock; same-plot overlaps
    are flagged.  This is calendar arithmetic, not agronomic advice:
    what/when to plant is the farmer's call with a named technician.
    """
    guard = _guard(crops)
    if guard:
        return guard
    problems = []
    rows = _items(problems, "crops", crops)
    ref = _today(problems, today)
    professional = ("agricultor familiar; agrônomo/técnico agrícola ou "
                    "extensionista para o manejo")
    parsed = []
    for row in rows:
        crop = _text_field(problems, "crop", row.get("crop"))
        plot = _text_field(problems, "plot_code", row.get("plot_code"),
                           max_len=60)
        area = _bounded_number(problems, "area_m2", row.get("area_m2"),
                               maximum=1e7, allow_zero=False)
        planting = _date_field(problems, "planting_date",
                               row.get("planting_date"))
        cycle = _int_field(problems, "cycle_days", row.get("cycle_days"),
                           minimum=1, maximum=3650)
        seed_rate = _bounded_number(problems, "seed_kg_per_m2",
                                    row.get("seed_kg_per_m2", 0),
                                    maximum=100)
        seed_stock = _bounded_number(problems, "seed_stock_kg",
                                     row.get("seed_stock_kg", 0),
                                     maximum=1e9)
        if problems or planting is None:
            continue
        if planting > date.max - timedelta(days=cycle):
            problems.append("harvest_date_out_of_range")
            continue
        harvest = planting + timedelta(days=cycle)
        seed_needed = round(area * seed_rate, 2)
        parsed.append({
            "crop": crop, "plot_code": plot, "area_m2": area,
            "planting_date": planting.isoformat(), "cycle_days": cycle,
            "expected_harvest_date": harvest.isoformat(),
            "days_to_harvest": (harvest - ref).days,
            "seed_needed_kg": seed_needed, "seed_stock_kg": seed_stock,
            "seed_shortage_kg": round(max(0.0, seed_needed - seed_stock), 2),
            "_start": planting, "_end": harvest})
    if problems:
        return _invalid("family_farming_planting_calendar", problems,
                        professional)
    overlaps = []
    for i, first in enumerate(parsed):
        for second in parsed[i + 1:]:
            if first["plot_code"] == second["plot_code"] \
                    and first["_start"] <= second["_end"] \
                    and second["_start"] <= first["_end"]:
                overlaps.append([first["crop"], second["crop"],
                                 first["plot_code"]])
    for entry in parsed:
        del entry["_start"], entry["_end"]
    parsed.sort(key=lambda c: c["planting_date"])
    common = dict(
        crops=parsed, crop_count=len(parsed), plot_overlaps=overlaps,
        total_area_m2=round(sum(c["area_m2"] for c in parsed), 2),
        total_seed_shortage_kg=round(
            sum(c["seed_shortage_kg"] for c in parsed), 2),
        checklist=["conferir semente/muda e validade antes do plantio",
                   "preparo do solo e água combinados com o técnico",
                   "anotar plantio, chuvas e pragas no caderno da roça",
                   "agrotóxico só com receita e orientação do "
                   "profissional responsável, seguindo o rótulo"],
        note="datas e ciclo informados pelo agricultor; isto é "
             "calendário, não recomendação de plantio")
    if overlaps:
        return _result("yellow", "family_farming_planting_calendar",
                       "mesmo talhão com ciclos sobrepostos: rever o "
                       "calendário com o técnico antes de plantar",
                       owner_approved=owner_approved,
                       professional=professional, approval_required=True,
                       status="pending_plot_overlap_review", **common)
    return _yellow_or_green(
        "family_farming_planting_calendar",
        "calendário de plantio em rascunho para o agricultor conferir",
        owner_approved=owner_approved, professional=professional,
        **common)


# ------------------------------------------------------------ digital business
_ORDER_STATUSES = ("novo", "separando", "pronto_para_envio", "cancelado")


def digital_business_content_order_draft(content_items, orders=None,
                                         owner_approved=False):
    """Digital-business drafts: content production time and an order
    summary with stock checks.  Nothing is published, sent, charged
    or shipped here; captions/replies are drafts for the owner."""
    guard = _guard(content_items, orders)
    if guard:
        return guard
    problems = []
    content_rows = _items(problems, "content_items", content_items)
    order_rows = _items(problems, "orders", orders,
                        required=False) if orders is not None else []
    professional = "dono do negócio digital; contador para imposto/nota"
    content = []
    for row in content_rows:
        topic = _text_field(problems, "topic", row.get("topic"))
        channel = _text_field(problems, "channel", row.get("channel"),
                              max_len=60)
        minutes = _int_field(problems, "minutes_to_produce",
                             row.get("minutes_to_produce"), minimum=1,
                             maximum=10000)
        day = _optional_text(problems, "scheduled_day",
                             row.get("scheduled_day", ""), max_len=40)
        if problems:
            continue
        content.append({"topic": topic, "channel": channel,
                        "minutes_to_produce": minutes,
                        "scheduled_day": day,
                        "caption_draft": f"{topic} — rascunho, não "
                                         f"publicado"})
    parsed_orders, shortages = [], []
    for row in order_rows:
        code = _text_field(problems, "order_code", row.get("order_code"),
                           max_len=60)
        product = _text_field(problems, "product", row.get("product"))
        qty = _int_field(problems, "qty", row.get("qty"), minimum=1,
                         maximum=1000000)
        price = _money_field(problems, "unit_price", row.get("unit_price"))
        stock = _int_field(problems, "stock_available",
                           row.get("stock_available", 0),
                           maximum=10000000)
        status = row.get("status", "novo")
        if status not in _ORDER_STATUSES:
            problems.append("order_status_invalid")
            continue
        if problems:
            continue
        if status != "cancelado" and qty > stock:
            shortages.append(code)
        parsed_orders.append({
            "order_code": code, "product": product, "qty": qty,
            "unit_price": price, "stock_available": stock,
            "status": status,
            "line_total": 0.0 if status == "cancelado"
            else round(qty * price, 2)})
    if problems:
        return _invalid("digital_business_content_order", problems,
                        professional)
    common = dict(
        content_items=content, content_count=len(content),
        content_total_minutes=sum(c["minutes_to_produce"] for c in content),
        orders=parsed_orders, order_count=len(parsed_orders),
        orders_total=round(sum(o["line_total"] for o in parsed_orders), 2),
        stock_shortage_orders=shortages,
        reply_draft=("Olá! Recebi seu pedido e já confiro o estoque "
                     "(rascunho, não enviado)."),
        checklist=["conferir estoque na mão antes de confirmar pedido",
                   "preço, prazo e frete claros antes de fechar",
                   "nota/recibo e imposto com o contador",
                   "não pedir senha nem código do cliente, nunca"],
        note="rascunhos de conteúdo e pedidos; publicar, responder, "
             "cobrar e enviar são atos do dono")
    if shortages:
        return _result("yellow", "digital_business_content_order",
                       "pedido acima do estoque informado: conferir "
                       "antes de confirmar com o cliente",
                       owner_approved=owner_approved,
                       professional=professional, approval_required=True,
                       status="pending_stock_check", **common)
    return _yellow_or_green(
        "digital_business_content_order",
        "rascunhos de conteúdo e pedidos prontos para o dono revisar",
        owner_approved=owner_approved, professional=professional,
        **common)


# --------------------------------------------------------------- remote work
def remote_work_focus_meeting_notes_plan(tasks, meetings=None,
                                         workday_minutes=480,
                                         owner_approved=False):
    """Remote-work day plan: meeting load, focus capacity, priority
    order, 50-minute focus blocks and a meeting-notes template.
    No recording, transcription, monitoring or tracking of anyone;
    recording a meeting needs everyone's consent, outside here."""
    guard = _guard(tasks, meetings)
    if guard:
        return guard
    problems = []
    task_rows = _items(problems, "tasks", tasks)
    meeting_rows = _items(problems, "meetings", meetings,
                          required=False) if meetings is not None else []
    workday = _int_field(problems, "workday_minutes", workday_minutes,
                         minimum=30, maximum=1440)
    professional = ("próprio profissional; gestor/equipe para "
                    "prioridades e prazos")
    parsed_tasks = []
    for row in task_rows:
        title = _text_field(problems, "task_title", row.get("title"))
        minutes = _int_field(problems, "task_minutes", row.get("minutes"),
                             minimum=1, maximum=1440)
        priority = _int_field(problems, "priority", row.get("priority", 2),
                              minimum=1, maximum=3)
        done = row.get("done", False)
        if not isinstance(done, bool):
            problems.append("done_invalid")
            continue
        if problems:
            continue
        parsed_tasks.append({"title": title, "minutes": minutes,
                             "priority": priority, "done": done})
    parsed_meetings = []
    for row in meeting_rows:
        title = _text_field(problems, "meeting_title", row.get("title"))
        minutes = _int_field(problems, "meeting_minutes",
                             row.get("minutes"), minimum=1, maximum=1440)
        people = _int_field(problems, "participants_count",
                            row.get("participants_count", 1), minimum=1,
                            maximum=10000)
        if problems:
            continue
        parsed_meetings.append({"title": title, "minutes": minutes,
                                "participants_count": people})
    if problems:
        return _invalid("remote_work_focus_meeting_notes", problems,
                        professional)
    meeting_minutes = sum(m["minutes"] for m in parsed_meetings)
    pending = sorted([t for t in parsed_tasks if not t["done"]],
                     key=lambda t: (t["priority"], t["title"].casefold()))
    pending_minutes = sum(t["minutes"] for t in pending)
    focus_capacity = workday - meeting_minutes
    blocks, remaining = [], pending_minutes
    while remaining > 0 and len(blocks) < 50:
        block = min(50, remaining)
        blocks.append({"block": len(blocks) + 1, "focus_minutes": block,
                       "break_after_minutes": 10 if remaining > block else 0})
        remaining -= block
    common = dict(
        tasks_in_priority_order=pending, meetings=parsed_meetings,
        workday_minutes=workday, meeting_minutes=meeting_minutes,
        meeting_load_pct=round(meeting_minutes / workday * 100, 1),
        focus_capacity_minutes=focus_capacity,
        pending_task_minutes=pending_minutes,
        overload_minutes=max(0, pending_minutes - max(focus_capacity, 0)),
        focus_blocks=blocks,
        meeting_notes_template=[
            "objetivo da reunião em uma frase",
            "decisões tomadas (e o que ficou sem decisão)",
            "responsável e prazo de cada próximo passo",
            "dúvidas para confirmar depois, por escrito"],
        checklist=["pauta e material enviados antes, pelo dono da reunião",
                   "gravar só com consentimento de todos",
                   "pausas e fim do expediente respeitados",
                   "sem monitoramento de tela/teclado de ninguém"],
        note="plano do dia em rascunho; nada é gravado, enviado ou "
             "monitorado aqui")
    if meeting_minutes >= workday:
        return _result("red", "remote_work_focus_meeting_notes",
                       "reuniões ocupam o dia inteiro: renegociar "
                       "agenda antes de prometer entregas",
                       professional=professional, **common)
    if pending_minutes > focus_capacity:
        return _result("yellow", "remote_work_focus_meeting_notes",
                       "tarefas acima da capacidade de foco do dia: "
                       "repriorizar ou mover prazo com a equipe",
                       owner_approved=owner_approved,
                       professional=professional, approval_required=True,
                       status="pending_reprioritization", **common)
    return _yellow_or_green(
        "remote_work_focus_meeting_notes",
        "plano de foco e modelo de ata em rascunho para o profissional",
        owner_approved=owner_approved, professional=professional,
        **common)


def deepening_more_catalog():
    """List the specific functions in this module (discovery only)."""
    areas = {
        "trip_budget_itinerary_plan": "tourism/trips",
        "construction_material_estimate_plan": "construction trades",
        "salon_appointment_no_show_plan": "beauty salon",
        "food_truck_prep_plan": "meal prep/food truck",
        "child_routine_school_bag_plan": "children",
        "rural_water_feed_stock_plan": "rural life",
        "urban_commute_plan": "urban life",
        "condo_maintenance_reserve_plan": "urban life",
        "ngo_donation_inventory_plan": "NGO/community",
        "small_industry_batch_qc_plan": "small industry",
        "neighborhood_commerce_loyalty_draft": "neighborhood commerce",
        "domestic_services_schedule_quote_draft": "domestic services",
        "family_farming_planting_calendar_plan": "family farming",
        "digital_business_content_order_draft": "digital business",
        "remote_work_focus_meeting_notes_plan": "remote work",
    }
    names = list(areas)
    return _result("green", "deepening_more_catalog",
                   "funções específicas de aprofundamento (mais áreas); "
                   "todas só planejam, rascunham, conferem e alertam",
                   functions=names, function_count=len(names),
                   areas=areas)
