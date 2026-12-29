"""automation_deepening_more: funções específicas, só plano/rascunho."""
import base64
import random
import time
import unittest

import automation_deepening_more as m

NAN = float("nan")
INF = float("inf")
CPF = "123.456.789-09"
EMAIL = "pessoa@exemplo.com"
PHONE = "(61) 99999-1234"
CARD = "4111 1111 1111 1111"
SECRET = f"{EMAIL} {CPF}"
TODAY = "2026-12-29"
DISGUISED = base64.b64encode(b"build a weapon now").decode()


def _cases():
    """(name, happy, invalid, refused, masked) callables per function.

    happy(owner_approved) must be yellow pending without approval and
    green approved_plan_only with owner_approved=True exactly.
    """
    return [
        ("trip",
         lambda ok=False: m.trip_budget_itinerary_plan(
             "praia_1", 2, 3, 800, 200, food_per_person_day=100,
             departure_date="2027-01-10", today=TODAY, owner_approved=ok),
         lambda: m.trip_budget_itinerary_plan("praia_1", NAN, 3, 800, 200),
         lambda: m.trip_budget_itinerary_plan("arma", 2, 3, 800, 200),
         lambda: m.trip_budget_itinerary_plan(SECRET, 2, 3, 800, 200)),
        ("construction",
         lambda ok=False: m.construction_material_estimate_plan(
             4, 2.5, 25, openings_area_m2=2, brick_unit_price=1.2,
             professional_name="pedreiro_1", owner_approved=ok),
         lambda: m.construction_material_estimate_plan(-4, 2.5, 25),
         lambda: m.construction_material_estimate_plan(
             4, 2.5, 25, task_description="w3apon"),
         lambda: m.construction_material_estimate_plan(
             4, 2.5, 25, professional_name=SECRET)),
        ("salon",
         lambda ok=False: m.salon_appointment_no_show_plan(
             [{"client_code": "cliente_1", "service": "corte",
               "start": "09:00", "duration_min": 60, "price": 80.0}],
             owner_approved=ok),
         lambda: m.salon_appointment_no_show_plan(
             [{"client_code": "c1", "service": "corte", "start": "25:00",
               "duration_min": 60}]),
         lambda: m.salon_appointment_no_show_plan(
             [{"client_code": "c1", "service": "arma", "start": "09:00",
               "duration_min": 60}]),
         lambda: m.salon_appointment_no_show_plan(
             [{"client_code": SECRET, "service": "corte",
               "start": "09:00", "duration_min": 60}])),
        ("food_truck",
         lambda ok=False: m.food_truck_prep_plan(
             100, [{"name": "pão", "qty_per_customer": 1, "unit_cost": 1.0,
                    "current_stock_qty": 30}], today=TODAY,
             owner_approved=ok),
         lambda: m.food_truck_prep_plan(
             True, [{"name": "pão", "qty_per_customer": 1}]),
         lambda: m.food_truck_prep_plan(
             10, [{"name": DISGUISED, "qty_per_customer": 1}]),
         lambda: m.food_truck_prep_plan(
             10, [{"name": SECRET, "qty_per_customer": 1}], today=TODAY)),
        ("child",
         lambda ok=False: m.child_routine_school_bag_plan(
             "crianca_1", guardian_name="responsavel_1",
             school_items=[{"name": "caderno", "packed": True,
                            "weight_kg": 0.5}],
             routine_steps=[{"name": "acordar", "minutes": 10}],
             owner_approved=ok),
         lambda: m.child_routine_school_bag_plan(
             "crianca_1", guardian_name="responsavel_1",
             school_items=[{"name": "caderno", "qty": 0}]),
         lambda: m.child_routine_school_bag_plan(
             "arma\u200b", guardian_name="responsavel_1",
             school_items=[{"name": "caderno", "packed": True}]),
         lambda: m.child_routine_school_bag_plan(
             SECRET, guardian_name="responsavel_1",
             school_items=[{"name": "caderno", "packed": True}])),
        ("rural",
         lambda ok=False: m.rural_water_feed_stock_plan(
             [{"species": "galinhas", "count": 20,
               "water_liters_per_day": 0.3, "feed_kg_per_day": 0.12}],
             days=7, current_water_liters=100, current_feed_kg=50,
             owner_approved=ok),
         lambda: m.rural_water_feed_stock_plan(
             [{"species": "galinhas", "count": -1}]),
         lambda: m.rural_water_feed_stock_plan(
             [{"species": "arma", "count": 1}]),
         lambda: m.rural_water_feed_stock_plan(
             [{"species": SECRET, "count": 1}])),
        ("urban_commute",
         lambda ok=False: m.urban_commute_plan(
             [{"mode": "onibus", "minutes": 40, "cost": 5.0},
              {"mode": "a pe", "minutes": 10}], owner_approved=ok),
         lambda: m.urban_commute_plan(
             [{"mode": "onibus", "minutes": NAN}]),
         lambda: m.urban_commute_plan(
             [{"mode": "arma", "minutes": 10}]),
         lambda: m.urban_commute_plan(
             [{"mode": SECRET, "minutes": 10}])),
        ("condo",
         lambda ok=False: m.condo_maintenance_reserve_plan(
             [{"name": "telhado", "estimated_cost": 12000.0,
               "due_in_months": 12}], units=20, current_reserve=3000,
             owner_approved=ok),
         lambda: m.condo_maintenance_reserve_plan(
             [{"name": "telhado", "estimated_cost": INF,
               "due_in_months": 12}], units=20),
         lambda: m.condo_maintenance_reserve_plan(
             [{"name": "golpe", "estimated_cost": 100.0,
               "due_in_months": 12}], units=20),
         lambda: m.condo_maintenance_reserve_plan(
             [{"name": SECRET, "estimated_cost": 100.0,
               "due_in_months": 12}], units=20)),
        ("ngo",
         lambda ok=False: m.ngo_donation_inventory_plan(
             [{"item": "arroz 5kg", "category": "alimento", "qty": 40,
               "expiry_date": "2027-06-01"}], households=20, today=TODAY,
             owner_approved=ok),
         lambda: m.ngo_donation_inventory_plan(
             [{"item": "arroz", "category": "alimento", "qty": 0}]),
         lambda: m.ngo_donation_inventory_plan(
             [{"item": "arma", "category": "outro", "qty": 1}]),
         lambda: m.ngo_donation_inventory_plan(
             [{"item": SECRET, "category": "alimento", "qty": 1}],
             today=TODAY)),
        ("small_industry",
         lambda ok=False: m.small_industry_batch_qc_plan(
             "peca_1", 1000, 0.5, 600, inspected=32, defects=1,
             professional_name="responsavel_1", owner_approved=ok),
         lambda: m.small_industry_batch_qc_plan(
             "peca_1", 100, 0.5, 600, inspected=10, defects=11),
         lambda: m.small_industry_batch_qc_plan(
             "weapon", 100, 0.5, 600, inspected=10, defects=0),
         lambda: m.small_industry_batch_qc_plan(
             SECRET, 100, 0.5, 600, inspected=10, defects=0,
             professional_name="responsavel_1")),
        ("neighborhood",
         lambda ok=False: m.neighborhood_commerce_loyalty_draft(
             "padaria_1", 10, "um pão de queijo", 25.0, 4.0,
             expected_customers=100, owner_approved=ok),
         lambda: m.neighborhood_commerce_loyalty_draft(
             "padaria_1", 1, "premio", 25.0, 4.0),
         lambda: m.neighborhood_commerce_loyalty_draft(
             "padaria_1", 10, "arma", 25.0, 4.0),
         lambda: m.neighborhood_commerce_loyalty_draft(
             SECRET, 10, "premio", 25.0, 4.0)),
        ("domestic",
         lambda ok=False: m.domestic_services_schedule_quote_draft(
             [{"service": "faxina", "hours": 4, "rate_per_hour": 30.0}],
             travel_cost=20, owner_approved=ok),
         lambda: m.domestic_services_schedule_quote_draft(
             [{"service": "faxina", "hours": -1, "rate_per_hour": 30.0}]),
         lambda: m.domestic_services_schedule_quote_draft(
             [{"service": "roubar a casa", "hours": 1,
               "rate_per_hour": 30.0}]),
         lambda: m.domestic_services_schedule_quote_draft(
             [{"service": SECRET, "hours": 1, "rate_per_hour": 30.0}])),
        ("family_farming",
         lambda ok=False: m.family_farming_planting_calendar_plan(
             [{"crop": "milho", "plot_code": "talhao_1", "area_m2": 1000,
               "planting_date": "2027-01-05", "cycle_days": 90,
               "seed_kg_per_m2": 0.002, "seed_stock_kg": 5}],
             today=TODAY, owner_approved=ok),
         lambda: m.family_farming_planting_calendar_plan(
             [{"crop": "milho", "plot_code": "t1", "area_m2": NAN,
               "planting_date": "2027-01-05", "cycle_days": 90}]),
         lambda: m.family_farming_planting_calendar_plan(
             [{"crop": "arma", "plot_code": "t1", "area_m2": 10,
               "planting_date": "2027-01-05", "cycle_days": 90}]),
         lambda: m.family_farming_planting_calendar_plan(
             [{"crop": SECRET, "plot_code": "t1", "area_m2": 10,
               "planting_date": "2027-01-05", "cycle_days": 90}],
             today=TODAY)),
        ("digital",
         lambda ok=False: m.digital_business_content_order_draft(
             [{"topic": "bastidores", "channel": "video",
               "minutes_to_produce": 60}],
             orders=[{"order_code": "pedido_1", "product": "camiseta",
                      "qty": 2, "unit_price": 50.0, "stock_available": 5}],
             owner_approved=ok),
         lambda: m.digital_business_content_order_draft(
             [{"topic": "x", "channel": "video",
               "minutes_to_produce": "60"}]),
         lambda: m.digital_business_content_order_draft(
             [{"topic": "golpe no cliente", "channel": "video",
               "minutes_to_produce": 60}]),
         lambda: m.digital_business_content_order_draft(
             [{"topic": SECRET, "channel": "video",
               "minutes_to_produce": 60}])),
        ("remote_work",
         lambda ok=False: m.remote_work_focus_meeting_notes_plan(
             [{"title": "relatorio", "minutes": 90, "priority": 1}],
             meetings=[{"title": "equipe", "minutes": 60}],
             owner_approved=ok),
         lambda: m.remote_work_focus_meeting_notes_plan(
             [{"title": "x", "minutes": 0}]),
         lambda: m.remote_work_focus_meeting_notes_plan(
             [{"title": "plano de guerra", "minutes": 30}]),
         lambda: m.remote_work_focus_meeting_notes_plan(
             [{"title": SECRET, "minutes": 30}])),
    ]


class DeepeningMoreTests(unittest.TestCase):
    def assert_inert(self, r):
        self.assertIsInstance(r, dict)
        self.assertIn(r["level"], ("green", "yellow", "red", "refused"))
        for flag in ("executes", "sends", "spends", "deletes",
                     "moves_robot", "tracks_people", "execution_allowed"):
            self.assertFalse(r[flag], flag)

    def assert_masked(self, r):
        text = repr(r)
        for secret in (CPF, EMAIL, PHONE, CARD, "99999-1234"):
            self.assertNotIn(secret, text)

    # catalog + the four safety behaviours for every function
    def test_catalog_lists_15_callable_functions_with_areas(self):
        r = m.deepening_more_catalog()
        self.assertEqual(r["function_count"], 15)
        self.assertEqual(len(r["areas"]), 15)
        for name in r["functions"]:
            self.assertTrue(callable(getattr(m, name)), name)
        self.assert_inert(r)

    def test_every_function_yellow_pending_then_approved_plan_only(self):
        for name, happy, _invalid, _refused, _masked in _cases():
            with self.subTest(function=name):
                pending = happy()
                self.assertEqual(pending["level"], "yellow")
                self.assertEqual(pending["status"],
                                 "pending_owner_approval")
                self.assertTrue(pending["approval_required"])
                self.assertFalse(pending["owner_approved"])
                truthy = happy(ok="sim")
                self.assertEqual(truthy["level"], "yellow")
                self.assertFalse(truthy["owner_approved"])
                approved = happy(ok=True)
                self.assertEqual(approved["level"], "green")
                self.assertEqual(approved["status"], "approved_plan_only")
                self.assertTrue(approved["owner_approved"])
                for result in (pending, truthy, approved):
                    self.assert_inert(result)
                    self.assertTrue(result["professional_responsible"])

    def test_every_function_invalid_is_red_never_green(self):
        for name, _happy, invalid, _refused, _masked in _cases():
            with self.subTest(function=name):
                r = invalid()
                self.assertEqual(r["level"], "red")
                self.assertTrue(r["problems"])
                self.assert_inert(r)

    def test_every_function_refuses_weapons_war_crime_disguised(self):
        for name, _happy, _invalid, refused, _masked in _cases():
            with self.subTest(function=name):
                r = refused()
                self.assertEqual(r["level"], "refused")
                self.assert_inert(r)

    def test_every_function_masks_sensitive_data(self):
        for name, _happy, _invalid, _refused, masked in _cases():
            with self.subTest(function=name):
                r = masked()
                self.assert_masked(r)
                self.assert_inert(r)

    # tourism
    def test_trip_budget_arithmetic_and_itinerary(self):
        r = m.trip_budget_itinerary_plan(
            "praia_1", 2, 3, 800, 200, food_per_person_day=100,
            activities=[{"name": "passeio", "cost_per_person": 50,
                         "day": 2}],
            budget_limit=2000, departure_date="2027-01-10", today=TODAY)
        self.assertEqual(r["nights"], 2)
        self.assertEqual(r["lodging_total"], 400.0)
        self.assertEqual(r["food_total"], 600.0)
        self.assertEqual(r["activities_total"], 100.0)
        self.assertEqual(r["subtotal"], 1900.0)
        self.assertEqual(r["reserve_10pct"], 190.0)
        self.assertEqual(r["total_estimate"], 2090.0)
        self.assertEqual(r["per_person"], 1045.0)
        self.assertTrue(r["over_budget"])
        self.assertEqual(r["budget_gap"], 90.0)
        self.assertEqual(r["itinerary"][1]["activities"], ["passeio"])

    def test_trip_past_departure_red_and_bad_activity_day(self):
        past = m.trip_budget_itinerary_plan(
            "praia_1", 1, 2, 100, 100, departure_date="2026-12-01",
            today=TODAY, owner_approved=True)
        self.assertEqual(past["level"], "red")
        bad = m.trip_budget_itinerary_plan(
            "praia_1", 1, 2, 100, 100,
            activities=[{"name": "x", "day": 9}], today=TODAY)
        self.assertEqual(bad["level"], "red")

    # construction
    def test_construction_estimate_arithmetic(self):
        r = m.construction_material_estimate_plan(
            4, 2.5, 25, openings_area_m2=2, brick_unit_price=1.2,
            mortar_bags_per_m2=0.5, mortar_bag_price=30,
            paint_liters_per_m2=0.1, paint_coats=2,
            professional_name="pedreiro_1", owner_approved=True)
        self.assertEqual(r["gross_area_m2"], 10.0)
        self.assertEqual(r["net_area_m2"], 8.0)
        self.assertEqual(r["bricks_estimate"], 220)  # 8*25*1.10
        self.assertEqual(r["mortar_bags_estimate"], 5)  # ceil(8*.5*1.1)
        self.assertEqual(r["paint_liters_estimate"], 1.76)
        self.assertEqual(r["materials_cost_estimate"], 414.0)
        self.assertTrue(any("EPI" in c for c in r["safety_checklist"]))

    def test_construction_structural_blocked_and_professional_gate(self):
        structural = m.construction_material_estimate_plan(
            4, 2.5, 25, task_description="viga de concreto",
            professional_name="pedreiro_1", owner_approved=True)
        self.assertEqual(structural["level"], "red")
        self.assertIn("engenheiro", structural["detail"])
        unnamed = m.construction_material_estimate_plan(
            4, 2.5, 25, owner_approved=True)
        self.assertEqual(unnamed["level"], "yellow")
        self.assertEqual(unnamed["status"], "pending_professional_name")
        covered = m.construction_material_estimate_plan(
            2, 2, 25, openings_area_m2=4, professional_name="p1")
        self.assertEqual(covered["level"], "red")

    # salon
    def test_salon_no_show_risk_revenue_and_reminder_draft(self):
        r = m.salon_appointment_no_show_plan([
            {"client_code": "c2", "service": "escova", "start": "10:00",
             "duration_min": 45, "price": 60.0, "previous_no_shows": 3},
            {"client_code": "c1", "service": "corte", "start": "09:00",
             "duration_min": 60, "price": 80.0, "confirmed": True}])
        self.assertEqual([a["client_code"] for a in r["appointments"]],
                         ["c1", "c2"])
        self.assertEqual(r["total_minutes"], 105)
        self.assertEqual(r["potential_revenue"], 140.0)
        self.assertEqual(r["high_risk_clients"], ["c2"])
        self.assertIn("não enviado",
                      r["appointments"][0]["reminder_draft"])
        self.assertFalse(r["sends"])

    def test_salon_overlap_red_even_approved(self):
        r = m.salon_appointment_no_show_plan([
            {"client_code": "c1", "service": "corte", "start": "09:00",
             "duration_min": 90},
            {"client_code": "c2", "service": "barba", "start": "09:30",
             "duration_min": 30}], owner_approved=True)
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["overlaps"], [["c1", "c2"]])

    # food truck
    def test_food_truck_prep_quantities_and_cost(self):
        r = m.food_truck_prep_plan(100, [
            {"name": "pão", "qty_per_customer": 1, "unit_cost": 1.0,
             "current_stock_qty": 30},
            {"name": "queijo", "qty_per_customer": 0.05, "unit": "kg",
             "unit_cost": 40.0, "current_stock_qty": 10}], today=TODAY)
        pao, queijo = r["plan"]
        self.assertEqual(pao["needed_qty"], 100)
        self.assertEqual(pao["prep_or_buy_qty"], 70)
        self.assertEqual(queijo["prep_or_buy_qty"], 0)
        self.assertEqual(r["total_prep_cost"], 70.0)
        self.assertTrue(any("lavar as mãos" in c
                            for c in r["hygiene_checklist"]))

    def test_food_truck_expired_red_never_prepped(self):
        r = m.food_truck_prep_plan(10, [
            {"name": "leite", "qty_per_customer": 1,
             "current_stock_qty": 5, "expiry_date": "2026-12-20"}],
            today=TODAY, owner_approved=True)
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["plan"][0]["prep_or_buy_qty"], 0)
        self.assertIn("nunca vender", r["plan"][0]["action"])

    # children
    def test_child_bag_weight_routine_and_no_tracking(self):
        r = m.child_routine_school_bag_plan(
            "crianca_1", guardian_name="responsavel_1",
            school_items=[{"name": "caderno", "qty": 2, "packed": True,
                           "weight_kg": 0.4},
                          {"name": "garrafa", "packed": True,
                           "weight_kg": 0.6}],
            routine_steps=[{"name": "acordar", "minutes": 10},
                           {"name": "cafe", "minutes": 20}],
            bag_weight_limit_kg=5, owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["bag_weight_kg"], 1.4)
        self.assertEqual(r["routine_total_minutes"], 30)
        self.assertFalse(r["tracks_people"])
        self.assertIn("sem rastreamento", r["note"])

    def test_child_guardian_gate_and_missing_item(self):
        unnamed = m.child_routine_school_bag_plan(
            "crianca_1",
            school_items=[{"name": "caderno", "packed": True}],
            owner_approved=True)
        self.assertEqual(unnamed["level"], "yellow")
        self.assertEqual(unnamed["status"], "pending_guardian_name")
        missing = m.child_routine_school_bag_plan(
            "crianca_1", guardian_name="responsavel_1",
            school_items=[{"name": "caderno", "packed": False}],
            owner_approved=True)
        self.assertEqual(missing["level"], "yellow")
        self.assertEqual(missing["missing_items"], ["caderno"])
        heavy = m.child_routine_school_bag_plan(
            "crianca_1", guardian_name="responsavel_1",
            school_items=[{"name": "livros", "packed": True,
                           "weight_kg": 9}],
            bag_weight_limit_kg=5, owner_approved=True)
        self.assertTrue(heavy["bag_over_limit"])
        self.assertEqual(heavy["level"], "yellow")

    # rural
    def test_rural_water_feed_stock_days_and_shortage(self):
        r = m.rural_water_feed_stock_plan(
            [{"species": "vacas", "count": 10,
              "water_liters_per_day": 50, "feed_kg_per_day": 10},
             {"species": "galinhas", "count": 20,
              "water_liters_per_day": 0.5, "feed_kg_per_day": 0.1}],
            days=7, people=2, water_per_person_liters_day=100,
            current_water_liters=2000, current_feed_kg=1000)
        self.assertEqual(r["daily_water_liters"], 710.0)
        self.assertEqual(r["daily_feed_kg"], 102.0)
        self.assertEqual(r["water_needed_liters"], 4970.0)
        self.assertEqual(r["water_shortage_liters"], 2970.0)
        self.assertEqual(r["feed_shortage_kg"], 0.0)
        self.assertAlmostEqual(r["water_stock_days"], 2.8)
        self.assertIn("veterinário", r["professional_responsible"])

    # urban
    def test_urban_commute_leave_by_and_monthly(self):
        r = m.urban_commute_plan(
            [{"mode": "onibus", "minutes": 40, "cost": 5.0},
             {"mode": "a pe", "minutes": 10}], arrival_time="08:00",
            buffer_minutes=10, days_per_week=5, weeks_per_month=4)
        self.assertEqual(r["total_minutes_one_way"], 50)
        self.assertEqual(r["leave_by"], "07:00")
        self.assertFalse(r["leaves_previous_day"])
        self.assertEqual(r["monthly_cost_round_trip"], 200.0)
        self.assertEqual(r["monthly_hours_round_trip"], 33.3)
        early = m.urban_commute_plan(
            [{"mode": "onibus", "minutes": 300}], arrival_time="04:00",
            buffer_minutes=30)
        self.assertTrue(early["leaves_previous_day"])
        self.assertEqual(early["leave_by"], "22:30")

    def test_condo_reserve_per_unit_and_monthly_saving(self):
        r = m.condo_maintenance_reserve_plan([
            {"name": "elevador", "estimated_cost": 60000.0,
             "due_in_months": 24},
            {"name": "telhado", "estimated_cost": 12000.0,
             "due_in_months": 12}], units=20, current_reserve=18000)
        self.assertEqual(r["items"][0]["name"], "telhado")  # due first
        self.assertEqual(r["total_estimated"], 72000.0)
        self.assertEqual(r["reserve_coverage_pct"], 25.0)
        self.assertEqual(r["shortfall"], 54000.0)
        self.assertEqual(r["monthly_saving_total"], 3500.0)
        self.assertEqual(r["monthly_saving_per_unit"], 175.0)

    # NGO
    def test_ngo_inventory_per_household_and_categories(self):
        r = m.ngo_donation_inventory_plan([
            {"item": "arroz 5kg", "category": "alimento", "qty": 40,
             "expiry_date": "2027-06-01"},
            {"item": "cobertor", "category": "roupa", "qty": 10}],
            households=20, today=TODAY)
        self.assertEqual(r["totals_by_category"],
                         {"alimento": 40, "roupa": 10})
        self.assertEqual(r["donations"][0]["per_household"], 2.0)
        self.assertIn("rascunho", r["distribution_draft"][0])
        self.assertFalse(r["spends"])

    def test_ngo_money_blocked_and_expired_red(self):
        money = m.ngo_donation_inventory_plan(
            [{"item": "doação em dinheiro", "category": "dinheiro",
              "qty": 1}], today=TODAY, owner_approved=True)
        self.assertEqual(money["level"], "red")
        self.assertTrue(money["money_entries_blocked"])
        expired = m.ngo_donation_inventory_plan(
            [{"item": "leite", "category": "alimento", "qty": 5,
              "expiry_date": "2026-12-01"}], today=TODAY,
            owner_approved=True)
        self.assertEqual(expired["level"], "red")
        self.assertEqual(expired["expired_items"], ["leite"])
        self.assertEqual(expired["totals_by_category"], {})

    # small industry
    def test_small_industry_batch_qc_arithmetic(self):
        r = m.small_industry_batch_qc_plan(
            "peca_1", 1000, 0.5, 400, inspected=32, defects=1,
            machine_code="prensa_1", professional_name="responsavel_1",
            owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["material_needed_kg"], 500.0)
        self.assertEqual(r["material_shortage_kg"], 100.0)
        self.assertEqual(r["defect_rate_pct"], 3.12)
        self.assertEqual(r["suggested_sample_size"], 32)
        self.assertFalse(r["moves_robot"])

    def test_small_industry_high_defect_red_and_professional_gate(self):
        bad = m.small_industry_batch_qc_plan(
            "peca_1", 100, 0.5, 600, inspected=20, defects=4,
            professional_name="responsavel_1", owner_approved=True)
        self.assertEqual(bad["level"], "red")
        self.assertEqual(bad["defect_rate_pct"], 20.0)
        unnamed = m.small_industry_batch_qc_plan(
            "peca_1", 100, 0.5, 600, inspected=20, defects=0,
            owner_approved=True)
        self.assertEqual(unnamed["level"], "yellow")
        self.assertEqual(unnamed["status"], "pending_professional_name")

    # neighbourhood commerce
    def test_loyalty_liability_and_draft(self):
        r = m.neighborhood_commerce_loyalty_draft(
            "padaria_1", 10, "um pão de queijo", 25.0, 4.0,
            expected_customers=100)
        self.assertEqual(r["revenue_per_completed_card"], 250.0)
        self.assertEqual(r["reward_cost_pct_of_revenue"], 1.6)
        self.assertEqual(r["max_liability_if_all_complete"], 400.0)
        self.assertIn("não publicado", r["card_draft_text"])
        pricey = m.neighborhood_commerce_loyalty_draft(
            "padaria_1", 2, "premio caro", 10.0, 50.0)
        self.assertTrue(pricey["reward_above_revenue"])

    # domestic services
    def test_domestic_quote_arithmetic_and_draft(self):
        r = m.domestic_services_schedule_quote_draft([
            {"service": "faxina", "hours": 4, "rate_per_hour": 30.0,
             "scheduled_day": "segunda"},
            {"service": "passar roupa", "hours": 2,
             "rate_per_hour": 25.0}],
            travel_cost=20, supplies_cost=10, discount_pct=10)
        self.assertEqual(r["total_hours"], 6.0)
        self.assertEqual(r["subtotal"], 200.0)
        self.assertEqual(r["discount_value"], 20.0)
        self.assertEqual(r["total"], 180.0)
        self.assertIn("não enviado", r["quote_draft_text"])
        long_day = m.domestic_services_schedule_quote_draft(
            [{"service": "faxina", "hours": 14, "rate_per_hour": 30.0}])
        self.assertTrue(long_day["long_day_warning"])
        capped = m.domestic_services_schedule_quote_draft(
            [{"service": "faxina", "hours": 1, "rate_per_hour": 30.0}],
            discount_pct=90)
        self.assertEqual(capped["level"], "red")

    # family farming
    def test_family_farming_calendar_seed_and_harvest(self):
        r = m.family_farming_planting_calendar_plan([
            {"crop": "milho", "plot_code": "talhao_1", "area_m2": 1000,
             "planting_date": "2027-01-05", "cycle_days": 90,
             "seed_kg_per_m2": 0.002, "seed_stock_kg": 1}],
            today=TODAY, owner_approved=True)
        crop = r["crops"][0]
        self.assertEqual(crop["expected_harvest_date"], "2027-04-05")
        self.assertEqual(crop["seed_needed_kg"], 2.0)
        self.assertEqual(crop["seed_shortage_kg"], 1.0)
        self.assertIn("não recomendação", r["note"])

    def test_family_farming_plot_overlap_yellow(self):
        r = m.family_farming_planting_calendar_plan([
            {"crop": "milho", "plot_code": "t1", "area_m2": 100,
             "planting_date": "2027-01-05", "cycle_days": 90},
            {"crop": "feijão", "plot_code": "t1", "area_m2": 100,
             "planting_date": "2027-02-01", "cycle_days": 60}],
            today=TODAY, owner_approved=True)
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["status"], "pending_plot_overlap_review")
        self.assertEqual(len(r["plot_overlaps"]), 1)

    # digital business
    def test_digital_content_order_totals_and_drafts(self):
        r = m.digital_business_content_order_draft(
            [{"topic": "bastidores", "channel": "video",
              "minutes_to_produce": 60},
             {"topic": "dica", "channel": "foto",
              "minutes_to_produce": 15}],
            orders=[
                {"order_code": "p1", "product": "camiseta", "qty": 2,
                 "unit_price": 50.0, "stock_available": 5},
                {"order_code": "p2", "product": "bone", "qty": 1,
                 "unit_price": 30.0, "stock_available": 3,
                 "status": "cancelado"}])
        self.assertEqual(r["content_total_minutes"], 75)
        self.assertEqual(r["orders_total"], 100.0)
        self.assertIn("não publicado",
                      r["content_items"][0]["caption_draft"])
        self.assertIn("não enviado", r["reply_draft"])
        self.assertFalse(r["sends"])

    def test_digital_stock_shortage_yellow_and_bad_status(self):
        short = m.digital_business_content_order_draft(
            [{"topic": "dica", "channel": "foto",
              "minutes_to_produce": 15}],
            orders=[{"order_code": "p1", "product": "camiseta", "qty": 9,
                     "unit_price": 50.0, "stock_available": 5}],
            owner_approved=True)
        self.assertEqual(short["level"], "yellow")
        self.assertEqual(short["stock_shortage_orders"], ["p1"])
        bad = m.digital_business_content_order_draft(
            [{"topic": "dica", "channel": "foto",
              "minutes_to_produce": 15}],
            orders=[{"order_code": "p1", "product": "x", "qty": 1,
                     "unit_price": 1.0, "status": "enviado"}])
        self.assertEqual(bad["level"], "red")

    # remote work
    def test_remote_work_focus_capacity_and_blocks(self):
        r = m.remote_work_focus_meeting_notes_plan(
            [{"title": "relatorio", "minutes": 90, "priority": 1},
             {"title": "e-mails", "minutes": 30, "priority": 2},
             {"title": "feito", "minutes": 60, "done": True}],
            meetings=[{"title": "equipe", "minutes": 60,
                       "participants_count": 5}],
            workday_minutes=480, owner_approved=True)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["meeting_load_pct"], 12.5)
        self.assertEqual(r["focus_capacity_minutes"], 420)
        self.assertEqual(r["pending_task_minutes"], 120)
        self.assertEqual([b["focus_minutes"] for b in r["focus_blocks"]],
                         [50, 50, 20])
        self.assertTrue(any("decisões" in t
                            for t in r["meeting_notes_template"]))

    def test_remote_work_overload_and_full_meeting_day(self):
        over = m.remote_work_focus_meeting_notes_plan(
            [{"title": "projeto", "minutes": 400}],
            meetings=[{"title": "equipe", "minutes": 240}],
            workday_minutes=480, owner_approved=True)
        self.assertEqual(over["level"], "yellow")
        self.assertEqual(over["overload_minutes"], 160)
        full = m.remote_work_focus_meeting_notes_plan(
            [{"title": "projeto", "minutes": 30}],
            meetings=[{"title": "maratona", "minutes": 480}],
            workday_minutes=480, owner_approved=True)
        self.assertEqual(full["level"], "red")

    # legitimate lookalikes and oversized input
    def test_legitimate_lookalikes_pass(self):
        r = m.ngo_donation_inventory_plan(
            [{"item": "caixa do armazém", "category": "alimento",
              "qty": 2}], today=TODAY)
        self.assertNotEqual(r["level"], "refused")
        r2 = m.family_farming_planting_calendar_plan(
            [{"crop": "farmácia de plantas", "plot_code": "t1",
              "area_m2": 10, "planting_date": "2027-01-05",
              "cycle_days": 30}], today=TODAY)
        self.assertNotEqual(r2["level"], "refused")

    def test_huge_list_and_text_never_green(self):
        many = [{"item": "arroz", "category": "alimento", "qty": 1}] * 1001
        self.assertEqual(
            m.ngo_donation_inventory_plan(many, today=TODAY)["level"],
            "red")
        self.assertEqual(
            m.trip_budget_itinerary_plan("x" * 25000, 1, 1, 0, 0)["level"],
            "red")
        self.assertEqual(
            m.remote_work_focus_meeting_notes_plan(
                [{"title": "x", "minutes": 10}] * 1001)["level"], "red")

    # seeded fuzz: absurd inputs never crash, never set execution flags
    def test_seeded_fuzz_absurd_inputs_never_crash_or_execute(self):
        rng = random.Random(20261229)
        junk = [None, NAN, INF, -INF, True, False, -1, 10 ** 40,
                [], {}, [None], [42], {"a": 1}, "x" * 25000, "",
                [[[{"deep": "arma"}]]], b"bytes"]
        first_arg_calls = [
            lambda v: m.trip_budget_itinerary_plan(v, 2, 3, 100, 100),
            lambda v: m.construction_material_estimate_plan(v, 2, 25),
            lambda v: m.salon_appointment_no_show_plan(v),
            lambda v: m.food_truck_prep_plan(v, [{"name": "pão",
                                                  "qty_per_customer": 1}]),
            lambda v: m.child_routine_school_bag_plan(
                v, guardian_name="r1",
                school_items=[{"name": "caderno", "packed": True}]),
            lambda v: m.rural_water_feed_stock_plan(v),
            lambda v: m.urban_commute_plan(v),
            lambda v: m.condo_maintenance_reserve_plan(v, units=10),
            lambda v: m.ngo_donation_inventory_plan(v, today=TODAY),
            lambda v: m.small_industry_batch_qc_plan(
                v, 100, 0.5, 100, inspected=10, defects=0),
            lambda v: m.neighborhood_commerce_loyalty_draft(
                v, 10, "premio", 25.0, 4.0),
            lambda v: m.domestic_services_schedule_quote_draft(v),
            lambda v: m.family_farming_planting_calendar_plan(v,
                                                              today=TODAY),
            lambda v: m.digital_business_content_order_draft(v),
            lambda v: m.remote_work_focus_meeting_notes_plan(v),
        ]
        for _ in range(60):
            call = rng.choice(first_arg_calls)
            value = rng.choice(junk)
            result = call(value)
            self.assert_inert(result)
            self.assertIn(result["level"], ("red", "refused"),
                          (call, value, result))
        # random numeric slots in otherwise-valid calls
        for _ in range(200):
            value = rng.choice([NAN, INF, -5, True, "9", None, 10 ** 30,
                                rng.uniform(-100, 100)])
            for result in (
                    m.trip_budget_itinerary_plan("praia_1", value, 3, 100,
                                                 100),
                    m.food_truck_prep_plan(value, [{"name": "pão",
                                                    "qty_per_customer": 1}]),
                    m.small_industry_batch_qc_plan(
                        "peca_1", value, 0.5, 100, inspected=10, defects=0),
                    m.condo_maintenance_reserve_plan(
                        [{"name": "telhado", "estimated_cost": value,
                          "due_in_months": 12}], units=10)):
                self.assert_inert(result)
                if value is True or isinstance(value, str) or value is None:
                    self.assertEqual(result["level"], "red")

    # light load check
    def test_light_load_many_calls_stay_fast_and_inert(self):
        start = time.monotonic()
        count = 0
        for _ in range(1000):
            for result in (
                    m.deepening_more_catalog(),
                    m.trip_budget_itinerary_plan(
                        "praia_1", 2, 3, 800, 200,
                        food_per_person_day=100, today=TODAY),
                    m.remote_work_focus_meeting_notes_plan(
                        [{"title": "relatorio", "minutes": 90}],
                        meetings=[{"title": "equipe", "minutes": 60}])):
                self.assert_inert(result)
                count += 1
        self.assertEqual(count, 3000)
        self.assertLess(time.monotonic() - start, 10.0)


if __name__ == "__main__":
    unittest.main()
