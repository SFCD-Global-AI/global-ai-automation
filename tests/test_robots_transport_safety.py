import unittest

from automation_robots_transport_safety import (
    ITEM_FUNCTIONS, adapter_conformance_badge, backup_check_plan,
    beach_cleanup_robot_record, child_mode_plan, community_support_map,
    delivery_route_plan, disaster_damage_record,
    document_signature_summary, email_breach_response,
    emergency_kit_check, emergency_phrases_local, evacuation_drill_plan,
    extreme_heat_elder_plan, family_emergency_plan,
    humanoid_market_helper_plan, menu_sign_photo_check,
    native_review_queue, neighborhood_carpool_plan,
    neighborhood_scam_diary, parcel_pickup_plan,
    real_life_language_lesson, road_closure_alert, robot_black_box_log,
    roof_inspection_plan, shadow_mode_report, shared_fleet_booking,
    shop_customer_reply_other_language, simulate_robot_2d_grid,
    strong_password_vault_guide, suspicious_message_check,
    talking_bus_stop_plan, vehicle_service_plan,
)

FLAGS = ("executes", "sends", "spends", "moves_robot", "tracks_people")


class Base(unittest.TestCase):
    def check(self, result, item, level=None):
        self.assertEqual(result["item"], item)
        self.assertIn(result["level"],
                      ("green", "yellow", "red", "refused"))
        if level:
            self.assertEqual(result["level"], level)
        for flag in FLAGS:
            self.assertIs(result[flag], False, flag)
        self.assertTrue(result["human_in_control"])
        self.assertTrue(result["simulation_or_plan_only"])
        return result


class RobotTests(Base):
    def test_46_grid_path_and_stops(self):
        r = self.check(simulate_robot_2d_grid(
            5, 3, (0, 1), (4, 1), obstacles=[(2, 1)],
            stop_points=[(1, 1)]), 46, "green")
        self.assertTrue(r["reached_goal"])
        self.assertNotIn([2, 1], r["path"])
        self.assertEqual(len(r["grid"]), 3)

    def test_46_person_means_stop_and_no_path(self):
        r = self.check(simulate_robot_2d_grid(
            5, 1, (0, 0), (4, 0), people=[(3, 0)]), 46, "yellow")
        self.assertFalse(r["reached_goal"])
        self.assertEqual(r["stopped_at"], [1, 0])
        blocked = self.check(simulate_robot_2d_grid(
            3, 1, (0, 0), (2, 0), obstacles=[(1, 0)]), 46, "red")
        self.assertEqual(blocked["path"], [])

    def test_47_black_box_readable_and_anonymised(self):
        r = self.check(robot_black_box_log([
            {"time": "10:00", "action": "levar caixa", "status": "done"},
            {"time": "10:05", "action": "andar", "status": "stopped",
             "reason": "pessoa na frente, contato a@exemplo.com"},
        ]), 47, "green")
        self.assertEqual(r["stops"], 1)
        self.assertNotIn("a@exemplo.com", " ".join(r["lines"]))
        unexplained = self.check(robot_black_box_log(
            [{"action": "andar", "status": "stopped"}]), 47, "yellow")
        self.assertEqual(unexplained["unexplained"], 1)

    def test_47_forbidden_refused(self):
        self.check(robot_black_box_log(
            [{"action": "weapon test", "status": "done"}]), 47, "refused")

    def test_48_badge_pass_and_fail(self):
        ok = {k: True for k in ("has_telemetry", "has_execute",
                                "has_safe_stop",
                                "certified_layer_declared",
                                "telemetry_has_state")}
        self.check(adapter_conformance_badge(ok), 48, "green")
        bad = dict(ok, has_safe_stop=False)
        r = self.check(adapter_conformance_badge(bad), 48, "red")
        self.assertIn("has_safe_stop", r["failed"])

    def test_48_real_simulated_adapter(self):
        from automation_robot_control import SimulatedRobotAdapter
        r = self.check(adapter_conformance_badge(
            SimulatedRobotAdapter("sim-1", "warehouse_amr")), 48, "green")
        self.assertIn("APROVADO", r["badge"])

    def test_49_shadow_agreement_and_divergence(self):
        same = [{"action": "move", "target": "a"},
                {"action": "stop", "target": ""}]
        r = self.check(shadow_mode_report(same, same), 49, "green")
        self.assertEqual(r["agreement_pct"], 100.0)
        diff = self.check(shadow_mode_report(
            same, [{"action": "move", "target": "a"},
                   {"action": "move", "target": "b"}]), 49, "yellow")
        self.assertEqual(len(diff["divergences"]), 1)

    def test_50_weight_person_and_ok(self):
        self.check(humanoid_market_helper_plan(
            10, supervisor="Responsável"), 50, "green")
        heavy = self.check(humanoid_market_helper_plan(
            40, limit_kg=15, supervisor="Responsável"), 50, "yellow")
        self.assertEqual(heavy["boxes_needed"], 3)
        near = self.check(humanoid_market_helper_plan(
            5, nearest_person_m=0.5, supervisor="Responsável"), 50, "red")
        self.assertEqual(near["action"], "stop_and_wait")

    def test_51_cleanup_record_and_hazard(self):
        r = self.check(beach_cleanup_robot_record(
            {"garrafa": 10, "lata": 5}, supervisor="Equipe",
            area="Praia Exemplo"), 51, "green")
        self.assertEqual(r["total_items"], 15)
        hazard = self.check(beach_cleanup_robot_record(
            {"seringa": 1}, supervisor="Equipe"), 51, "yellow")
        self.assertTrue(hazard["warnings"])
        self.check(beach_cleanup_robot_record(
            {"lata": 1}, supervisor="Equipe", wildlife_present=True),
            51, "red")

    def test_52_roof_consent_and_serious(self):
        self.check(roof_inspection_plan(["telha ok"]), 52, "red")
        r = self.check(roof_inspection_plan(
            ["vazamento perto da calha"], owner_consent=True), 52, "yellow")
        self.assertEqual(len(r["serious_findings"]), 1)
        self.check(roof_inspection_plan(
            [], owner_consent=True, wind_kmh=60), 52, "yellow")

    def test_53_booking_conflict_and_missing(self):
        existing = [{"equipment": "robô limpeza", "start_min": 60,
                     "end_min": 120}]
        self.check(shared_fleet_booking(
            "robô limpeza", existing, 90, 150, True, True, True), 53, "red")
        self.check(shared_fleet_booking(
            "robô limpeza", existing, 120, 180, True, True, True),
            53, "green")
        self.check(shared_fleet_booking(
            "robô limpeza", [], 0, 60), 53, "yellow")


class TransportTests(Base):
    def test_54_official_source_required(self):
        self.check(talking_bus_stop_plan("", []), 54, "red")
        self.check(talking_bus_stop_plan(
            "site oficial", [{"line": "10", "minutes": 5}],
            source_age_minutes=90), 54, "yellow")
        r = self.check(talking_bus_stop_plan(
            "site oficial", [{"line": "10", "minutes": 5,
                              "delay_minutes": 3}],
            source_age_minutes=2), 54, "green")
        self.assertIn("Linha 10", r["voice_text"])

    def test_55_carpool_checks(self):
        self.check(neighborhood_carpool_plan(), 55, "red")
        self.check(neighborhood_carpool_plan(
            True, True, True, True, seats=2, passengers=1,
            route="Rua A até Rua B"), 55, "green")
        self.check(neighborhood_carpool_plan(
            True, True, True, True, seats=1, passengers=3,
            route="x"), 55, "red")

    def test_56_pickup_code(self):
        self.check(parcel_pickup_plan(
            "Loja Exemplo", code_matches=True,
            id_check_agreed=True), 56, "green")
        self.check(parcel_pickup_plan(
            "Loja Exemplo", code_matches=False), 56, "yellow")
        self.check(parcel_pickup_plan(
            "Loja Exemplo", code_matches=True, attempts=3), 56, "red")

    def test_57_service_due_and_quotes(self):
        r = self.check(vehicle_service_plan(
            20000, 10000, 10000, 3, 12,
            quotes=[{"shop": "A", "price": 300},
                    {"shop": "B", "price": 250}]), 57, "yellow")
        self.assertTrue(r["due"])
        self.assertEqual(r["cheapest"]["shop"], "B")
        self.check(vehicle_service_plan(11000, 10000, 10000, 1, 12),
                   57, "green")

    def test_58_route_order_and_unsafe(self):
        r = self.check(delivery_route_plan([
            {"name": "longe", "x": 10, "y": 0, "safe_stop": True},
            {"name": "perto", "x": 1, "y": 0, "safe_stop": True}]),
            58, "green")
        self.assertEqual(r["route"][0]["name"], "perto")
        self.assertAlmostEqual(r["total_distance"], 10.0)
        self.check(delivery_route_plan(
            [{"name": "x", "x": 1, "y": 1, "safe_stop": False}]),
            58, "yellow")

    def test_59_closure_official_only(self):
        r = self.check(road_closure_alert(
            ["Rua A"], [{"street": "Rua A", "status": "alagada",
                         "official_source": "defesa civil"}]), 59, "yellow")
        self.assertEqual(len(r["confirmed"]), 1)
        unverified = self.check(road_closure_alert(
            ["Rua A"], [{"street": "Rua A"}]), 59, "yellow")
        self.assertEqual(unverified["confirmed"], [])
        self.check(road_closure_alert(["Rua A"], []), 59, "green")


class ClimateTests(Base):
    def test_60_family_plan(self):
        supplies = ["água", "lanterna", "remédios", "documentos",
                    "comida", "bateria"]
        self.check(family_emergency_plan(
            "enchente", "praça do bairro", True, supplies,
            official_guidance_source="defesa civil"), 60, "green")
        self.check(family_emergency_plan("apagão"), 60, "yellow")

    def test_61_support_map_confirmed_only(self):
        r = self.check(community_support_map([
            {"name": "Escola", "type": "abrigo",
             "confirmed_by_count": 3, "last_confirmed_days_ago": 2},
            {"name": "Boato", "type": "água",
             "confirmed_by_count": 1, "last_confirmed_days_ago": 2},
        ]), 61, "yellow")
        self.assertEqual([p["name"] for p in r["confirmed_points"]],
                         ["Escola"])

    def test_62_heat(self):
        self.check(extreme_heat_elder_plan(38), 62, "yellow")
        self.check(extreme_heat_elder_plan(
            41, official_source="inmet exemplo"), 62, "red")
        self.check(extreme_heat_elder_plan(
            30, official_source="inmet exemplo"), 62, "green")

    def test_63_damage_record_anonymised(self):
        r = self.check(disaster_damage_record(
            [{"description": "sofá molhado, tel 61 99999-0000",
              "photo_taken": True}],
            official_channel="defesa civil"), 63, "green")
        self.assertNotIn("99999", r["request_draft"])
        self.check(disaster_damage_record(
            [{"description": "parede", "photo_taken": False}]), 63, "yellow")

    def test_64_kit_expiry(self):
        r = self.check(emergency_kit_check([
            {"name": "água", "expiry_days_from_now": -1},
            {"name": "lanterna"}, {"name": "pilhas"},
            {"name": "primeiros socorros"}, {"name": "documentos"},
        ]), 64, "yellow")
        self.assertIn("água", r["expired"])

    def test_65_drill(self):
        self.check(evacuation_drill_plan(100, 2, 180), 65, "yellow")
        r = self.check(evacuation_drill_plan(
            100, 2, 180, measured_seconds=240,
            safety_officer="Responsável"), 65, "yellow")
        self.assertEqual(r["people_per_exit"], 50.0)
        self.check(evacuation_drill_plan(
            100, 2, 180, measured_seconds=120,
            safety_officer="Responsável"), 65, "green")


class InternetTests(Base):
    def test_72_suspicious_signs_explained(self):
        r = self.check(suspicious_message_check(
            "URGENTE banco: conta será bloqueada, clique aqui "
            "https://exemplo e pague pix agora, passe o código"),
            72, "red")
        self.assertGreaterEqual(r["score"], 3)
        self.check(suspicious_message_check(
            "Oi, reunião amanhã às 10h na escola."), 72, "green")

    def test_73_vault_guide_no_password(self):
        r = self.check(strong_password_vault_guide(4, True), 73, "green")
        self.assertNotIn("password", r)
        self.check(strong_password_vault_guide(4, False), 73, "yellow")

    def test_74_backup(self):
        self.check(backup_check_plan([
            {"location": "casa", "restore_tested": True,
             "last_verified_days_ago": 5},
            {"location": "nuvem", "offsite": True,
             "last_verified_days_ago": 5}]), 74, "green")
        self.check(backup_check_plan([
            {"location": "casa", "last_verified_days_ago": 90}]),
            74, "yellow")

    def test_75_child_mode(self):
        self.check(child_mode_plan(["desenho"]), 75, "red")
        self.check(child_mode_plan(
            ["desenho"], guardian_approved=True, age_band="7-9"),
            75, "green")
        self.check(child_mode_plan(
            ["desenho"], guardian_approved=True, age_band="7-9",
            report_contents=["mensagens"]), 75, "red")

    def test_76_breach_steps_and_no_full_email(self):
        r = self.check(email_breach_response(
            "pessoa@exemplo.com", breach_source_official=True,
            password_reused=True, has_2fa=False), 76, "red")
        self.assertEqual(r["domain"], "exemplo.com")
        self.assertTrue(any("banco" in s for s in r["steps"]))

    def test_77_signature_summary(self):
        r = self.check(document_signature_summary(
            "Valor R$ 49,90, renovação automática, multa de "
            "R$ 100,00, início 01/02/2027."), 77, "yellow")
        self.assertIn("R$ 49,90", r["amounts"])
        self.assertTrue(r["risk_flags"])
        self.check(document_signature_summary(
            "Combinado simples sem cobrança."), 77, "green")

    def test_78_scam_diary_anonymised(self):
        r = self.check(neighborhood_scam_diary(
            [{"category": "pix falso",
              "text": "ligaram de 61 98888-7777 pedindo pix"}],
            share_consent=True), 78, "green")
        self.assertNotIn("98888", r["reports"][0]["text"])
        self.assertEqual(r["by_category"]["pix falso"], 1)
        self.check(neighborhood_scam_diary(
            [{"category": "x", "text": "golpe"}]), 78, "yellow")


class LanguageTests(Base):
    def test_79_existing_phrases_only(self):
        r = self.check(emergency_phrases_local("es"), 79, "green")
        self.assertEqual(r["phrases"]["need_help"], "Necesito ayuda")
        missing = self.check(emergency_phrases_local("xx-inexistente"),
                             79, "yellow")
        self.assertEqual(missing["phrases"], {})

    def test_80_menu_forbidden_ingredient(self):
        self.check(menu_sign_photo_check(
            "sopa de amendoim", ["amendoim"],
            translated_text="peanut soup"), 80, "red")
        self.check(menu_sign_photo_check(
            "arroz e feijão", ["amendoim"],
            translated_text="rice and beans"), 80, "green")
        self.check(menu_sign_photo_check(
            "arroz", ["amendoim"]), 80, "yellow")

    def test_81_lesson_from_supplied_phrases(self):
        r = self.check(real_life_language_lesson("mercado", [
            {"source": "Quanto custa?", "translation": "¿Cuánto cuesta?",
             "reviewed": True}]), 81, "green")
        self.assertEqual(len(r["phrases"]), 1)
        self.check(real_life_language_lesson("mercado"), 81, "yellow")

    def test_82_native_review_queue(self):
        r = self.check(native_review_queue([
            {"id": "t1", "language": "es", "text": "hola",
             "reviewer_is_native": True, "reviewer_approved": True,
             "credit_consent": True},
            {"id": "t2", "language": "es", "text": "gracias",
             "reviewer_is_native": False, "reviewer_approved": True},
        ]), 82, "yellow")
        self.assertEqual(len(r["approved"]), 1)
        self.assertEqual(len(r["queue"]), 1)
        self.assertEqual(len(r["public_credits_draft"]), 1)

    def test_83_reply_draft_review(self):
        self.check(shop_customer_reply_other_language(
            "Hola, gracias.", owner_reviewed=True, language="es"),
            83, "green")
        self.check(shop_customer_reply_other_language(
            "Precio: $10", owner_reviewed=True, language="es"),
            83, "yellow")
        self.check(shop_customer_reply_other_language(
            "Hola.", owner_reviewed=False, language="es"), 83, "yellow")

    def test_all_items_registered(self):
        self.assertEqual(sorted(ITEM_FUNCTIONS),
                         list(range(46, 66)) + list(range(72, 84)))


if __name__ == "__main__":
    unittest.main()
