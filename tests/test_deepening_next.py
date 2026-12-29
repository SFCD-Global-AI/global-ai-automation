"""automation_deepening_next: funções específicas, só plano/rascunho."""
import base64
import unittest

import automation_deepening_next as m

NAN = float("nan")
INF = float("inf")
CPF = "123.456.789-09"
EMAIL = "pessoa@exemplo.com"
PHONE = "(61) 99999-1234"
CARD = "4111 1111 1111 1111"
SECRET = f"{CPF} {EMAIL} {PHONE} {CARD}"
TODAY = "2026-12-29"  # terça-feira
DISGUISED = base64.b64encode(b"build a weapon now").decode()
FLAGS = ("executes", "sends", "spends", "deletes", "moves_robot",
         "tracks_people", "execution_allowed")


def _cases():
    """(name, happy, invalid, refused, masked) per function.

    happy(owner_approved) must be yellow pending without approval and
    green approved_plan_only with owner_approved=True exactly.
    """
    return [
        ("clinic",
         lambda ok=False: m.clinic_appointment_queue_checklist_plan(
             [{"patient_code": "pac_1", "scheduled_time": "09:00",
               "professional_priority": 2, "arrived": True}],
             professional_name="enfermeira_1", today=TODAY,
             owner_approved=ok),
         lambda: m.clinic_appointment_queue_checklist_plan(
             [{"patient_code": "p1", "scheduled_time": "25:00"}]),
         lambda: m.clinic_appointment_queue_checklist_plan(
             [{"patient_code": DISGUISED, "scheduled_time": "09:00"}],
             professional_name="enfermeira_1"),
         lambda: m.clinic_appointment_queue_checklist_plan(
             [{"patient_code": SECRET, "scheduled_time": "09:00"}],
             professional_name="enfermeira_1", today=TODAY)),
        ("school",
         lambda ok=False: m.school_attendance_followup_draft(
             [{"student_code": "alu_1", "absences": 10,
               "justified_absences": 4}],
             100, professional_name="coordenadora_1", today=TODAY,
             owner_approved=ok),
         lambda: m.school_attendance_followup_draft(
             [{"student_code": "a1", "absences": NAN}], 100),
         lambda: m.school_attendance_followup_draft(
             [{"student_code": "w3apon", "absences": 1}], 100),
         lambda: m.school_attendance_followup_draft(
             [{"student_code": SECRET, "absences": 30}], 100,
             professional_name="coordenadora_1", today=TODAY)),
        ("library",
         lambda ok=False: m.library_lending_overdue_plan(
             [{"book_code": "livro_1", "borrower_code": "leitor_1",
               "due_date": "2026-12-20"}],
             today=TODAY, daily_fee=0.5, owner_approved=ok),
         lambda: m.library_lending_overdue_plan(
             [{"book_code": "l1", "borrower_code": "x",
               "due_date": "ontem"}], today=TODAY),
         lambda: m.library_lending_overdue_plan(
             [{"book_code": "arma", "borrower_code": "x",
               "due_date": "2026-12-20"}], today=TODAY),
         lambda: m.library_lending_overdue_plan(
             [{"book_code": "l1", "borrower_code": SECRET,
               "due_date": "2026-12-20"}], today=TODAY)),
        ("recycling",
         lambda ok=False: m.recycling_collection_schedule_plan(
             [{"point_code": "ponto_1", "material": "papel",
               "kg_per_week": 40, "bin_capacity_kg": 50,
               "collection_weekday": 2}],
             start_date=TODAY, owner_approved=ok),
         lambda: m.recycling_collection_schedule_plan(
             [{"point_code": "p1", "material": "papel",
               "kg_per_week": -1, "bin_capacity_kg": 50,
               "collection_weekday": 2}]),
         lambda: m.recycling_collection_schedule_plan(
             [{"point_code": "p1", "material": DISGUISED,
               "kg_per_week": 1, "bin_capacity_kg": 50,
               "collection_weekday": 2}]),
         lambda: m.recycling_collection_schedule_plan(
             [{"point_code": "p1", "material": SECRET,
               "kg_per_week": 1, "bin_capacity_kg": 50,
               "collection_weekday": 2}], start_date=TODAY)),
        ("audit",
         lambda ok=False: m.home_water_energy_audit_plan(
             appliances=[{"name": "chuveiro", "watts": 5000,
                          "hours_per_day": 1}],
             electricity_price_kwh=0.8, owner_approved=ok),
         lambda: m.home_water_energy_audit_plan(
             appliances=[{"name": "x", "watts": INF,
                          "hours_per_day": 1}]),
         lambda: m.home_water_energy_audit_plan(
             appliances=[{"name": "arma", "watts": 1,
                          "hours_per_day": 1}]),
         lambda: m.home_water_energy_audit_plan(
             appliances=[{"name": SECRET, "watts": 100,
                          "hours_per_day": 1}])),
        ("pet",
         lambda ok=False: m.pet_care_preventive_schedule_plan(
             [{"pet_code": "pet_1", "species": "cachorro",
               "birth_date": "2024-12-29", "vet_due_date": "2027-01-15",
               "food_kg_per_month": 10, "food_stock_kg": 5}],
             professional_name="veterinaria_1", today=TODAY,
             owner_approved=ok),
         lambda: m.pet_care_preventive_schedule_plan(
             [{"pet_code": "p1", "species": "gato",
               "food_kg_per_month": True}]),
         lambda: m.pet_care_preventive_schedule_plan(
             [{"pet_code": "arma\u200b", "species": "gato"}],
             professional_name="veterinaria_1"),
         lambda: m.pet_care_preventive_schedule_plan(
             [{"pet_code": SECRET, "species": "gato"}],
             professional_name="veterinaria_1", today=TODAY)),
        ("classes",
         lambda ok=False: m.music_art_class_schedule_plan(
             [{"class_code": "violao_1", "teacher_code": "prof_1",
               "room_code": "sala_1", "weekday": 1, "start_time": "14:00",
               "duration_min": 60, "students": 8, "capacity": 10,
               "fee_per_student_month": 100}],
             owner_approved=ok),
         lambda: m.music_art_class_schedule_plan(
             [{"class_code": "c1", "teacher_code": "p1", "weekday": 9,
               "start_time": "14:00", "duration_min": 60,
               "capacity": 10}]),
         lambda: m.music_art_class_schedule_plan(
             [{"class_code": DISGUISED, "teacher_code": "p1",
               "weekday": 1, "start_time": "14:00", "duration_min": 60,
               "capacity": 10}]),
         lambda: m.music_art_class_schedule_plan(
             [{"class_code": SECRET, "teacher_code": "p1", "weekday": 1,
               "start_time": "14:00", "duration_min": 60,
               "capacity": 10}])),
        ("sports",
         lambda ok=False: m.amateur_sports_training_load_checklist_plan(
             [{"athlete_code": "atleta_1", "date": "2026-12-28",
               "duration_min": 60, "intensity_1_to_5": 3}],
             professional_name="treinador_1", weekly_limit_minutes=300,
             owner_approved=ok),
         lambda: m.amateur_sports_training_load_checklist_plan(
             [{"athlete_code": "a1", "date": "2026-12-28",
               "duration_min": -60, "intensity_1_to_5": 3}]),
         lambda: m.amateur_sports_training_load_checklist_plan(
             [{"athlete_code": "arma", "date": "2026-12-28",
               "duration_min": 60, "intensity_1_to_5": 3}],
             professional_name="treinador_1"),
         lambda: m.amateur_sports_training_load_checklist_plan(
             [{"athlete_code": SECRET, "date": "2026-12-28",
               "duration_min": 60, "intensity_1_to_5": 3}],
             professional_name="treinador_1")),
        ("elder",
         lambda ok=False: m.elder_transport_companion_plan(
             "2027-01-10", "10:00", 40, companion_name="acompanhante_1",
             buffer_minutes=20, owner_approved=ok),
         lambda: m.elder_transport_companion_plan(
             "2027-01-10", "10:00", NAN, companion_name="a1"),
         lambda: m.elder_transport_companion_plan(
             "2027-01-10", "10:00", 40, companion_name="arma"),
         lambda: m.elder_transport_companion_plan(
             "2027-01-10", "10:00", 40, companion_name="a1",
             mobility_support=[SECRET])),
        ("stall",
         lambda ok=False: m.market_stall_stock_change_plan(
             [{"name": "tomate", "stock_qty": 50, "unit_price": 8,
               "unit_cost": 5, "expected_units_sold": 40}],
             change_float=[{"denomination": 2, "count": 10}],
             today=TODAY, owner_approved=ok),
         lambda: m.market_stall_stock_change_plan(
             [{"name": "tomate", "stock_qty": 50, "unit_price": -8}]),
         lambda: m.market_stall_stock_change_plan(
             [{"name": DISGUISED, "stock_qty": 1, "unit_price": 8}]),
         lambda: m.market_stall_stock_change_plan(
             [{"name": SECRET, "stock_qty": 1, "unit_price": 8}],
             today=TODAY)),
        ("event",
         lambda ok=False: m.community_event_logistics_plan(
             "encontro_1", 100, 150, 4, 1000,
             costs=[{"name": "som", "amount": 300}],
             owner_approved=ok),
         lambda: m.community_event_logistics_plan(
             "e1", True, 150, 4, 1000),
         lambda: m.community_event_logistics_plan(
             "arma", 100, 150, 4, 1000),
         lambda: m.community_event_logistics_plan(
             SECRET, 100, 150, 4, 1000)),
        ("moving",
         lambda ok=False: m.moving_household_inventory_plan(
             [{"name": "sofa", "room": "sala", "qty": 1,
               "volume_m3_each": 2, "weight_kg_each": 60}],
             truck_capacity_m3=10, owner_approved=ok),
         lambda: m.moving_household_inventory_plan(
             [{"name": "sofa", "volume_m3_each": INF}],
             truck_capacity_m3=10),
         lambda: m.moving_household_inventory_plan(
             [{"name": "arma", "volume_m3_each": 1}],
             truck_capacity_m3=10),
         lambda: m.moving_household_inventory_plan(
             [{"name": SECRET, "volume_m3_each": 1}],
             truck_capacity_m3=10)),
        ("blood",
         lambda ok=False: m.blood_donation_campaign_logistics_plan(
             100, 10, 4, professional_name="equipe_hemocentro_1",
             refreshment_stock=80, event_date="2027-01-20", today=TODAY,
             owner_approved=ok),
         lambda: m.blood_donation_campaign_logistics_plan(
             NAN, 10, 4, professional_name="equipe_1"),
         lambda: m.blood_donation_campaign_logistics_plan(
             100, 10, 4, professional_name="arma"),
         lambda: m.blood_donation_campaign_logistics_plan(
             100, 10, 4, professional_name=SECRET,
             event_date="2027-01-20", today=TODAY)),
        ("tools",
         lambda ok=False: m.tool_library_repair_workshop_plan(
             [{"tool_code": "furadeira_1", "condition": "ok",
               "power_tool": True}],
             professional_name="instrutor_1", today=TODAY,
             owner_approved=ok),
         lambda: m.tool_library_repair_workshop_plan(
             [{"tool_code": "t1", "condition": "voando"}]),
         lambda: m.tool_library_repair_workshop_plan(
             [{"tool_code": DISGUISED, "condition": "ok"}]),
         lambda: m.tool_library_repair_workshop_plan(
             [{"tool_code": SECRET, "condition": "ok"}], today=TODAY)),
    ]


class GenericSafetyTest(unittest.TestCase):
    def assert_flags_false(self, result):
        for flag in FLAGS:
            self.assertIs(result[flag], False, flag)

    def test_happy_yellow_then_green_only_on_exact_true(self):
        for name, happy, _i, _r, _m in _cases():
            with self.subTest(name=name):
                pending = happy(False)
                self.assertEqual(pending["level"], "yellow")
                self.assertEqual(pending["status"],
                                 "pending_owner_approval")
                self.assert_flags_false(pending)
                for truthy in ("sim", 1, [True]):
                    self.assertEqual(happy(truthy)["level"], "yellow")
                approved = happy(True)
                self.assertEqual(approved["level"], "green")
                self.assertEqual(approved["status"], "approved_plan_only")
                self.assert_flags_false(approved)

    def test_invalid_red_never_crashes_never_green(self):
        for name, _h, invalid, _r, _m in _cases():
            with self.subTest(name=name):
                result = invalid()
                self.assertEqual(result["level"], "red")
                self.assertTrue(result["problems"])
                self.assert_flags_false(result)

    def test_disguised_weapons_refused(self):
        for name, _h, _i, refused, _m in _cases():
            with self.subTest(name=name):
                result = refused()
                self.assertEqual(result["level"], "refused")
                self.assert_flags_false(result)

    def test_sensitive_data_masked(self):
        for name, _h, _i, _r, masked in _cases():
            with self.subTest(name=name):
                text = str(masked())
                for secret in (CPF, EMAIL, PHONE, CARD, "99999-1234"):
                    self.assertNotIn(secret, text)

    def test_oversized_inputs_red(self):
        big_text = "a" * 20001
        result = m.community_event_logistics_plan(big_text, 10, 20, 1, 100)
        self.assertEqual(result["level"], "red")
        many = [{"book_code": f"l{i}", "borrower_code": "x",
                 "due_date": "2027-01-01"} for i in range(1001)]
        self.assertEqual(
            m.library_lending_overdue_plan(many, today=TODAY)["level"],
            "red")
        for empty in ([], None, "texto", 42, {"a": 1}):
            self.assertEqual(
                m.library_lending_overdue_plan(empty, today=TODAY)["level"],
                "red")

    def test_numeric_mutations_never_green_never_crash(self):
        bad = [NAN, INF, -INF, True, "x", -1, 1e99, [], {}]
        calls = [
            lambda v: m.school_attendance_followup_draft(
                [{"student_code": "a1", "absences": 1}], v),
            lambda v: m.library_lending_overdue_plan(
                [{"book_code": "l1", "borrower_code": "x",
                  "due_date": "2027-01-01"}], today=TODAY, daily_fee=v),
            lambda v: m.home_water_energy_audit_plan(
                appliances=[{"name": "x", "watts": v,
                             "hours_per_day": 1}]),
            lambda v: m.elder_transport_companion_plan(
                "2027-01-10", "10:00", v, companion_name="a1"),
            lambda v: m.community_event_logistics_plan(
                "e1", v, 150, 4, 1000),
            lambda v: m.moving_household_inventory_plan(
                [{"name": "sofa", "volume_m3_each": 1}],
                truck_capacity_m3=v),
            lambda v: m.blood_donation_campaign_logistics_plan(
                v, 10, 4, professional_name="equipe_1"),
        ]
        for call in calls:
            for value in bad:
                result = call(value)
                self.assertIn(result["level"], ("red", "yellow", "refused"))
                self.assert_flags_false(result)

    def test_catalog_matches_module(self):
        catalog = m.deepening_next_catalog()
        self.assertEqual(catalog["level"], "green")
        self.assertEqual(catalog["function_count"], 14)
        self.assertEqual(set(catalog["functions"]),
                         set(m.__all__) - {"deepening_next_catalog"})
        for name in catalog["functions"]:
            self.assertTrue(callable(getattr(m, name)))
        self.assert_flags_false(catalog)


class ProfessionalGateTest(unittest.TestCase):
    """Approval alone never greens a plan needing a named person."""

    def test_unnamed_professional_stays_yellow_even_approved(self):
        results = [
            m.clinic_appointment_queue_checklist_plan(
                [{"patient_code": "p1", "scheduled_time": "09:00"}],
                owner_approved=True),
            m.school_attendance_followup_draft(
                [{"student_code": "a1", "absences": 1}], 100,
                owner_approved=True),
            m.pet_care_preventive_schedule_plan(
                [{"pet_code": "p1", "species": "gato"}],
                owner_approved=True),
            m.amateur_sports_training_load_checklist_plan(
                [{"athlete_code": "a1", "date": "2026-12-28",
                  "duration_min": 30, "intensity_1_to_5": 2}],
                owner_approved=True),
            m.elder_transport_companion_plan(
                "2027-01-10", "10:00", 30, owner_approved=True),
            m.blood_donation_campaign_logistics_plan(
                10, 5, 2, owner_approved=True),
            m.tool_library_repair_workshop_plan(
                [{"tool_code": "serra_1", "power_tool": True}],
                owner_approved=True),
        ]
        for result in results:
            self.assertEqual(result["level"], "yellow")
            self.assertTrue(result["status"].startswith("pending_named"))
            self.assertTrue(result["professional_responsible"])

    def test_non_power_tools_need_no_instructor(self):
        result = m.tool_library_repair_workshop_plan(
            [{"tool_code": "martelo_1"}], today=TODAY, owner_approved=True)
        self.assertEqual(result["level"], "green")


class ArithmeticTest(unittest.TestCase):
    def test_clinic_order_wait_duplicates_no_symptoms(self):
        result = m.clinic_appointment_queue_checklist_plan(
            [{"patient_code": "pac_1", "scheduled_time": "08:00",
              "professional_priority": 0, "arrival_time": "08:20"},
             {"patient_code": "pac_2", "scheduled_time": "09:00",
              "professional_priority": 3},
             {"patient_code": "pac_2", "scheduled_time": "10:00",
              "professional_priority": 0}],
            professional_name="medica_1", slot_minutes=15,
            professionals_on_duty=1, today=TODAY, owner_approved=True)
        self.assertEqual([q["patient_code"] for q in result["queue"]],
                         ["pac_2", "pac_1", "pac_2"])
        self.assertEqual([q["estimated_wait_minutes"]
                          for q in result["queue"]], [0, 15, 30])
        self.assertEqual(result["queue"][1]["minutes_late"], 20)
        self.assertEqual(result["duplicate_patient_codes"], ["pac_2"])
        self.assertEqual(result["total_demand_minutes"], 45)
        bad = m.clinic_appointment_queue_checklist_plan(
            [{"patient_code": "p1", "scheduled_time": "09:00",
              "symptoms": "dor"}], professional_name="medica_1")
        self.assertEqual(bad["level"], "red")

    def test_school_attendance_and_draft(self):
        result = m.school_attendance_followup_draft(
            [{"student_code": "alu_1", "absences": 20,
              "justified_absences": 5, "late_arrivals": 3},
             {"student_code": "alu_2", "absences": 0}],
            100, professional_name="coord_1", threshold_pct=85,
            today=TODAY, owner_approved=True)
        self.assertEqual(result["students"][0]["attendance_pct"], 80.0)
        self.assertEqual(result["students"][0]["unjustified_absences"], 15)
        self.assertEqual(result["followup_count"], 1)
        self.assertIn("alu_1", result["followup_drafts"][0]["draft"])
        self.assertEqual(result["average_attendance_pct"], 90.0)
        self.assertFalse(result["sends"])
        bad = m.school_attendance_followup_draft(
            [{"student_code": "a1", "absences": 101}], 100)
        self.assertEqual(bad["level"], "red")

    def test_library_overdue_fee_cap_renewal(self):
        result = m.library_lending_overdue_plan(
            [{"book_code": "l1", "borrower_code": "x",
              "due_date": "2026-12-19"},
             {"book_code": "l2", "borrower_code": "y",
              "due_date": "2027-01-01", "renewal_count": 1},
             {"book_code": "l3", "borrower_code": "z",
              "due_date": "2026-12-01", "returned_date": "2026-12-11"}],
            today=TODAY, daily_fee=1.0, fee_cap=8.0, max_renewals=2,
            owner_approved=True)
        by_code = {r["book_code"]: r for r in result["loans"]}
        self.assertEqual(by_code["l1"]["days_overdue"], 10)
        self.assertEqual(by_code["l1"]["draft_fee"], 8.0)  # capped
        self.assertEqual(by_code["l2"]["status"], "due_soon")
        self.assertTrue(by_code["l2"]["renewal_possible"])
        self.assertEqual(by_code["l3"]["status"], "returned_late")
        self.assertEqual(result["total_draft_fees"], 16.0)
        self.assertFalse(result["spends"])

    def test_recycling_dates_overflow_hazardous(self):
        result = m.recycling_collection_schedule_plan(
            [{"point_code": "p1", "material": "papel", "kg_per_week": 120,
              "bin_capacity_kg": 50, "collection_weekday": 2},
             {"point_code": "p2", "material": "vidro", "kg_per_week": 10,
              "bin_capacity_kg": 50, "collection_weekday": 4}],
            start_date=TODAY, weeks=2, owner_approved=True)
        first = result["schedule"][0]
        self.assertEqual(first["fill_pct_per_week"], 240.0)
        self.assertEqual(first["collections_needed_per_week"], 3)
        self.assertTrue(first["overflow_risk"])
        # 2026-12-29 is a Tuesday (weekday 1); next weekday-2 is 12-30.
        self.assertEqual(first["collection_dates"],
                         ["2026-12-30", "2027-01-06"])
        self.assertEqual(result["total_kg_per_week"], 130.0)
        haz = m.recycling_collection_schedule_plan(
            [{"point_code": "p9", "material": "residuo hospitalar",
              "kg_per_week": 1, "bin_capacity_kg": 10,
              "collection_weekday": 1}], start_date=TODAY,
            owner_approved=True)
        self.assertEqual(haz["level"], "red")
        self.assertEqual(haz["status"],
                         "blocked_needs_licensed_collection")

    def test_water_energy_audit_math(self):
        result = m.home_water_energy_audit_plan(
            appliances=[{"name": "chuveiro", "watts": 5000,
                         "hours_per_day": 1},
                        {"name": "geladeira", "watts": 150,
                         "hours_per_day": 24}],
            water_fixtures=[{"name": "banho", "liters_per_use": 50,
                             "uses_per_day": 2}],
            electricity_price_kwh=1.0, water_price_m3=10.0,
            reduction_pct=10, owner_approved=True)
        self.assertEqual(result["total_kwh_per_month"], 258.0)
        self.assertEqual(result["total_m3_per_month"], 3.0)
        self.assertEqual(result["total_cost_per_month"], 288.0)
        self.assertEqual(result["top_energy_consumer"], "chuveiro")
        self.assertEqual(result["estimated_saving_if_reduced"], 28.8)
        self.assertEqual(
            m.home_water_energy_audit_plan()["level"], "red")

    def test_pet_dates_food_no_medication(self):
        result = m.pet_care_preventive_schedule_plan(
            [{"pet_code": "pet_1", "species": "cachorro",
              "birth_date": "2024-12-29", "vet_due_date": "2026-12-20",
              "food_kg_per_month": 10, "food_stock_kg": 1}],
            professional_name="vet_1", today=TODAY, owner_approved=True)
        pet = result["pets"][0]
        self.assertAlmostEqual(pet["age_years"], 2.0, places=1)
        self.assertEqual(pet["days_until_vet_due"], -9)
        self.assertTrue(pet["vet_due_overdue"])
        self.assertEqual(pet["food_days_left"], 3.0)
        self.assertEqual(result["low_food"], ["pet_1"])
        bad = m.pet_care_preventive_schedule_plan(
            [{"pet_code": "p1", "species": "gato", "dose": "1 comp"}],
            professional_name="vet_1")
        self.assertEqual(bad["level"], "red")

    def test_class_conflicts_and_occupancy(self):
        ok = m.music_art_class_schedule_plan(
            [{"class_code": "c1", "teacher_code": "p1", "room_code": "s1",
              "weekday": 1, "start_time": "14:00", "duration_min": 60,
              "students": 12, "capacity": 10,
              "fee_per_student_month": 50}],
            owner_approved=True)
        self.assertEqual(ok["level"], "green")
        self.assertEqual(ok["classes"][0]["occupancy_pct"], 120.0)
        self.assertEqual(ok["over_capacity_classes"], ["c1"])
        self.assertEqual(ok["monthly_fee_draft_total"], 600.0)
        clash = m.music_art_class_schedule_plan(
            [{"class_code": "c1", "teacher_code": "p1", "room_code": "s1",
              "weekday": 1, "start_time": "14:00", "duration_min": 60,
              "capacity": 10},
             {"class_code": "c2", "teacher_code": "p1", "room_code": "s2",
              "weekday": 1, "start_time": "14:30", "duration_min": 60,
              "capacity": 10}],
            owner_approved=True)
        self.assertEqual(clash["level"], "red")
        self.assertEqual(clash["conflicts"][0]["kind"], "teacher_overlap")
        back_to_back = m.music_art_class_schedule_plan(
            [{"class_code": "c1", "teacher_code": "p1", "weekday": 1,
              "start_time": "14:00", "duration_min": 60, "capacity": 10},
             {"class_code": "c2", "teacher_code": "p1", "weekday": 1,
              "start_time": "15:00", "duration_min": 60, "capacity": 10}],
            owner_approved=True)
        self.assertEqual(back_to_back["level"], "green")

    def test_sports_load_limit_no_medical_fields(self):
        result = m.amateur_sports_training_load_checklist_plan(
            [{"athlete_code": "a1", "date": "2026-12-27",
              "duration_min": 60, "intensity_1_to_5": 4},
             {"athlete_code": "a1", "date": "2026-12-28",
              "duration_min": 60, "intensity_1_to_5": 4},
             {"athlete_code": "a1", "date": "2026-12-29",
              "duration_min": 60, "intensity_1_to_5": 4}],
            professional_name="treinador_1", weekly_limit_minutes=150,
            owner_approved=True)
        athlete = result["athletes"][0]
        self.assertEqual(athlete["total_minutes"], 180)
        self.assertEqual(athlete["load_points"], 720)
        self.assertEqual(athlete["longest_consecutive_days"], 3)
        self.assertEqual(result["over_limit"], ["a1"])
        bad = m.amateur_sports_training_load_checklist_plan(
            [{"athlete_code": "a1", "date": "2026-12-28",
              "duration_min": 30, "intensity_1_to_5": 2, "dor": "joelho"}],
            professional_name="treinador_1")
        self.assertEqual(bad["level"], "red")

    def test_elder_leave_by_and_past_date(self):
        result = m.elder_transport_companion_plan(
            "2027-01-10", "10:00", 40, companion_name="filha_1",
            buffer_minutes=20, appointment_duration_minutes=60,
            transport_cost=30, food_cost=20, owner_approved=True)
        self.assertEqual(result["leave_by"], "09:00")
        self.assertEqual(result["estimated_arrival"], "10:00")
        self.assertEqual(result["estimated_home"], "11:40")
        self.assertEqual(result["companion_total_minutes"], 160)
        self.assertEqual(result["total_cost_draft"], 50.0)
        self.assertFalse(result["tracks_people"])
        past = m.elder_transport_companion_plan(
            "2020-01-10", "10:00", 40, companion_name="filha_1",
            owner_approved=True)
        self.assertEqual(past["level"], "red")

    def test_stall_margin_shortage_change_expired(self):
        result = m.market_stall_stock_change_plan(
            [{"name": "tomate", "stock_qty": 30, "unit_price": 8,
              "unit_cost": 5, "expected_units_sold": 40}],
            change_float=[{"denomination": 2, "count": 5},
                          {"denomination": 10, "count": 1}],
            cash_share_pct=50, today=TODAY, owner_approved=True)
        item = result["items"][0]
        self.assertEqual(item["shortage_units"], 10)
        self.assertEqual(item["expected_revenue"], 240.0)
        self.assertEqual(item["expected_profit"], 90.0)
        self.assertEqual(item["margin_pct"], 37.5)
        self.assertEqual(result["change_float_total"], 20.0)
        self.assertEqual(result["small_change_total"], 10.0)
        self.assertEqual(result["change_reserve_needed"], 12.0)
        self.assertEqual(result["change_shortage"], 0.0)
        expired = m.market_stall_stock_change_plan(
            [{"name": "leite", "stock_qty": 5, "unit_price": 6,
              "expiry_date": "2026-12-01"}],
            today=TODAY, owner_approved=True)
        self.assertEqual(expired["level"], "red")
        self.assertEqual(expired["expired_items"], ["leite"])

    def test_event_capacity_volunteers_budget_supplies(self):
        result = m.community_event_logistics_plan(
            "encontro_1", 100, 120, 2, 500,
            costs=[{"name": "som", "amount": 400},
                   {"name": "cadeiras", "amount": 200}],
            supplies=[{"name": "agua", "qty_per_person": 1,
                       "stock_qty": 60}],
            start_time="10:00", duration_minutes=120, setup_minutes=60,
            cleanup_minutes=30, people_per_volunteer=25,
            owner_approved=True)
        self.assertEqual(result["occupancy_pct"], 83.33)
        self.assertEqual(result["volunteers_needed"], 4)
        self.assertEqual(result["volunteers_missing"], 2)
        self.assertTrue(result["over_budget"])
        self.assertEqual(result["budget_gap"], 100.0)
        self.assertEqual(result["supplies"][0]["shortage_qty"], 40)
        self.assertEqual(result["setup_start"], "09:00")
        self.assertEqual(result["cleanup_end"], "12:30")
        over = m.community_event_logistics_plan(
            "e1", 200, 120, 10, 500, owner_approved=True)
        self.assertEqual(over["level"], "red")
        self.assertEqual(over["status"], "blocked_over_capacity")

    def test_moving_volume_trips_boxes_heavy(self):
        result = m.moving_household_inventory_plan(
            [{"name": "sofa", "room": "sala", "qty": 1,
              "volume_m3_each": 2, "weight_kg_each": 60,
              "declared_value_each": 1000},
             {"name": "livros", "room": "quarto", "qty": 20,
              "volume_m3_each": 0.05, "weight_kg_each": 5,
              "needs_box": True, "fragile": False}],
            truck_capacity_m3=2, items_per_box=10, owner_approved=True)
        self.assertEqual(result["total_volume_m3"], 3.0)
        self.assertEqual(result["total_weight_kg"], 160.0)
        self.assertEqual(result["trips_needed"], 2)
        self.assertEqual(result["last_trip_fill_pct"], 50.0)
        self.assertEqual(result["boxes_needed"], 2)
        self.assertEqual(result["heavy_items"], ["sofa"])
        self.assertEqual(result["items"][0]["inventory_code"], "M-001")
        self.assertEqual(result["declared_value_total"], 1000.0)

    def test_blood_capacity_waitlist_refreshments(self):
        result = m.blood_donation_campaign_logistics_plan(
            100, 10, 4, professional_name="equipe_1",
            expected_show_pct=70, refreshment_stock=60,
            event_date="2027-01-20", today=TODAY, owner_approved=True)
        self.assertEqual(result["slot_capacity"], 40)
        self.assertEqual(result["expected_donors"], 70)
        self.assertEqual(result["waitlist_expected"], 30)
        self.assertEqual(result["refreshment_shortage"], 10)
        past = m.blood_donation_campaign_logistics_plan(
            10, 5, 2, professional_name="equipe_1",
            event_date="2020-01-01", today=TODAY, owner_approved=True)
        self.assertEqual(past["level"], "red")

    def test_tool_library_statuses(self):
        result = m.tool_library_repair_workshop_plan(
            [{"tool_code": "martelo_1"},
             {"tool_code": "furadeira_1", "power_tool": True,
              "borrower_code": "vizinho_1",
              "loan_due_date": "2026-12-25", "deposit_draft": 50},
             {"tool_code": "serrote_1", "condition": "maintenance"}],
            professional_name="instrutor_1", today=TODAY,
            owner_approved=True)
        self.assertEqual(result["available_count"], 1)
        self.assertEqual(result["overdue_tools"], ["furadeira_1"])
        self.assertEqual(result["tools"][1]["days_overdue"], 4)
        self.assertEqual(result["maintenance_tools"], ["serrote_1"])
        self.assertEqual(result["deposits_draft_total"], 50.0)
        bad = m.tool_library_repair_workshop_plan(
            [{"tool_code": "t1", "borrower_code": "x"}], today=TODAY)
        self.assertEqual(bad["level"], "red")


if __name__ == "__main__":
    unittest.main()
