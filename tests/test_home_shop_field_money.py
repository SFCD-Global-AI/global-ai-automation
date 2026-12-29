"""Casa 1-8 + Lojinha 9-16 + Campo 17-24 + Dinheiro 66-71: plano/rascunho."""
import unittest

import automation_home_shop_field_money as m


class HomeShopFieldMoneyTests(unittest.TestCase):
    def assert_inert(self, r):
        self.assertIn(r["level"], ("green", "yellow", "red", "refused"))
        self.assertFalse(r["executes"]); self.assertFalse(r["sends"])
        self.assertFalse(r["spends"]); self.assertFalse(r["deletes"])

    def test_coverage_map_has_all_30_items(self):
        self.assertEqual(sorted(m.ITEM_COVERAGE),
                         list(range(1, 25)) + list(range(66, 72)))
        for name in m.ITEM_COVERAGE.values():
            self.assertTrue(callable(getattr(m, name)), name)

    # Casa 1-8
    def test_01_emergency_card_needs_consent_and_refuses_real_data(self):
        r = m.emergency_card_qr("pessoa_1", "familia_1")
        self.assertEqual(r["level"], "yellow"); self.assertFalse(r["printable"])
        self.assertIn("EMERGENCIA", r["qr_payload"]); self.assert_inert(r)
        r = m.emergency_card_qr("pessoa_1", "familia_1", consent_confirmed=True)
        self.assertEqual(r["level"], "green"); self.assertTrue(r["printable"])
        real = m.emergency_card_qr("pessoa_1", "(61) 99999-1234",
                                   consent_confirmed=True)
        self.assertEqual(real["level"], "refused")

    def test_02_visit_mode(self):
        r = m.visit_mode_plan(4, days=2, children_coming=True)
        self.assertEqual(r["level"], "green"); self.assertEqual(r["servings_estimate"], 8)
        self.assertTrue(any("remedios" in c for c in r["checklist"]))
        self.assertEqual(m.visit_mode_plan(0)["level"], "red")

    def test_03_maintenance_diary_warranty_and_photos(self):
        r = m.home_maintenance_diary([
            {"service": "troca de torneira", "date": "2026-01-10", "cost": 150,
             "warranty_months": 12, "photo_before": True, "photo_after": True},
            {"service": "pintura", "date": "2026-02-01", "cost": 400}],
            today="2026-06-01")
        self.assertEqual(r["level"], "yellow")  # pintura sem fotos
        self.assertTrue(r["records"][0]["warranty_active"])
        self.assertEqual(r["total_cost"], 550.0); self.assert_inert(r)

    def test_04_utility_bill_anomaly(self):
        r = m.utility_bill_anomaly("luz", [100, 110, 105, 108], 210)
        self.assertEqual(r["level"], "red"); self.assertGreater(r["change_pct"], 90)
        self.assertTrue(r["checklist"])
        ok = m.utility_bill_anomaly("agua", [50, 52, 51], 53)
        self.assertEqual(ok["level"], "green")
        self.assertEqual(m.utility_bill_anomaly("luz", [100], 200)["level"], "yellow")

    def test_05_fair_task_rotation_balances_points(self):
        r = m.fair_task_rotation(["morador_a", "morador_b"],
                                 [{"name": "louca", "effort": 2},
                                  {"name": "lixo", "effort": 1},
                                  {"name": "banheiro", "effort": 2}], weeks=2)
        self.assertEqual(r["level"], "green")
        self.assertLessEqual(r["points_spread"], 2)
        self.assertEqual(len(r["schedule"]), 6)

    def test_06_vacation_plan_needs_helper_for_pet(self):
        r = m.vacation_home_plan(5, plants=3, pets=1)
        self.assertEqual(r["level"], "red"); self.assertEqual(r["action"], "needs_helper")
        r = m.vacation_home_plan(3, plants=3, pets=1, helper_code="vizinho_1")
        self.assertEqual(r["level"], "green")
        self.assertEqual(len(r["daily_confirmation_draft"]), 3)

    def test_07_pantry_inventory_shopping_draft(self):
        r = m.pantry_inventory_plan([
            {"item": "arroz", "qty": 1, "min_qty": 2, "confidence": 0.95},
            {"item": "arroz", "qty": 0, "min_qty": 2, "confidence": 0.9},
            {"item": "cafe", "qty": 0, "min_qty": 1, "confidence": 0.4}])
        self.assertEqual(r["level"], "yellow"); self.assertIn("cafe", r["confirm_items"])
        buys = {s["item"]: s["buy_qty"] for s in r["shopping_draft"]}
        self.assertEqual(buys, {"arroz": 1, "cafe": 1}); self.assert_inert(r)

    def test_08_strange_noise_guide_and_danger(self):
        r = m.strange_noise_guide(location="banheiro", sound="agua no cano")
        self.assertEqual(r["level"], "yellow")
        self.assertTrue(any("encanamento" in g for g in r["likely_areas"]))
        danger = m.strange_noise_guide(danger_signs=["cheiro de gas"])
        self.assertEqual(danger["level"], "red")
        self.assertEqual(m.strange_noise_guide()["level"], "yellow")

    # Lojinha 9-16
    def test_09_showcase_and_order_need_owner_approval(self):
        stock = [{"name": "bolo", "price": 20, "qty": 3},
                 {"name": "pao", "price": 5, "qty": 0}]
        r = m.shop_showcase(stock)
        self.assertEqual(r["level"], "yellow"); self.assertFalse(r["published"])
        self.assertEqual([i["name"] for i in r["showcase"]], ["bolo"])
        self.assertIn("rascunho", r["whatsapp_order_draft"])
        order = m.shop_order_draft("bolo", 2, 20)
        self.assertEqual(order["level"], "yellow"); self.assertFalse(order["sold"])
        order = m.shop_order_draft("bolo", 2, 20, owner_approved=True)
        self.assertEqual(order["level"], "green"); self.assertEqual(order["total"], 40.0)
        self.assertFalse(order["sold"]); self.assert_inert(order)

    def test_10_fiado_reminder_draft_not_sent(self):
        r = m.fiado_reminder_draft("cliente_7", 35.5, "2026-01-10")
        self.assertEqual(r["level"], "yellow"); self.assertIn("35.50", r["draft"])
        self.assert_inert(r)
        real = m.fiado_reminder_draft("cliente@exemplo.com", 10, "2026-01-10")
        self.assertEqual(real["level"], "refused")

    def test_11_price_label_qr_and_expired(self):
        r = m.price_label_qr("queijo", 30, origin="produtor local",
                             expiry_date="2026-02-01", today="2026-01-01")
        self.assertEqual(r["level"], "green"); self.assertIn("validade=2026-02-01", r["qr_payload"])
        expired = m.price_label_qr("queijo", 30, expiry_date="2025-12-31",
                                   today="2026-01-01")
        self.assertEqual(expired["level"], "red")

    def test_12_end_of_day_leftovers_promotion_draft(self):
        items = [{"name": "bolo", "qty": 2, "price": 20, "expiry_date": "2026-01-01"},
                 {"name": "leite", "qty": 5, "price": 6, "expiry_date": "2026-01-02"},
                 {"name": "arroz", "qty": 9, "price": 10, "expiry_date": "2026-06-01"}]
        r = m.end_of_day_leftovers(items, today="2026-01-01")
        self.assertEqual(r["level"], "yellow")
        promo = {p["name"]: p for p in r["promotion_draft"]}
        self.assertEqual(promo["bolo"]["promo_price"], 10.0)
        self.assertNotIn("arroz", promo)
        bad = m.end_of_day_leftovers(
            [{"name": "x", "qty": 1, "price": 1, "expiry_date": "2025-12-01"}],
            today="2026-01-01")
        self.assertEqual(bad["level"], "red")

    def test_13_supplier_comparator(self):
        r = m.supplier_comparator([
            {"name": "fornecedor_a", "prices": [10, 12], "lead_days": [3, 5]},
            {"name": "fornecedor_b", "prices": [9, 9], "lead_days": [7, 7]}])
        self.assertEqual(r["cheapest"], "fornecedor_b")
        self.assertEqual(r["fastest"], "fornecedor_a")
        self.assertEqual(r["level"], "yellow")  # comprar exige o dono
        self.assertEqual(m.supplier_comparator([])["level"], "yellow")

    def test_14_audio_catalog_script(self):
        r = m.audio_catalog_script([{"name": "bolo de cenoura", "price": 20}])
        self.assertEqual(r["level"], "green")
        self.assertTrue(any("20.00" in line for line in r["script_lines"]))
        self.assertGreater(r["estimated_seconds"], 0)

    def test_15_returns_log_flags_problem_product(self):
        r = m.returns_log_report(
            [{"product": "garrafa", "reason": "vazando", "qty": 3},
             {"product": "copo", "reason": "tamanho", "qty": 1}],
            sold_by_product={"garrafa": 20, "copo": 50})
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["problem_flags"][0]["product"], "garrafa")
        self.assertEqual(r["by_reason"]["vazando"], 3)

    def test_16_sunday_opening_simulator(self):
        r = m.sunday_opening_simulator(500, {"funcionario": 150, "luz": 30})
        self.assertEqual(r["total_cost"], 180.0); self.assertEqual(r["net_base"], 320.0)
        self.assertLess(r["net_low"], r["net_base"])
        loss = m.sunday_opening_simulator(100, {"funcionario": 300})
        self.assertEqual(loss["level"], "red")

    # Campo/viveiro 17-24
    def test_17_field_voice_notebook_organizes_transcript(self):
        r = m.field_voice_notebook(
            "hoje reguei 2 canteiros; depois colhi 10 caixas de tomate",
            day="2026-01-05")
        kinds = [a["activity"] for a in r["activities"]]
        self.assertEqual(kinds, ["irrigacao", "colheita"])
        self.assertEqual(r["activities"][1]["numbers_mentioned"], [10.0])
        self.assertEqual(r["level"], "yellow")  # produtor confirma
        self.assertEqual(m.field_voice_notebook("")["level"], "yellow")
        self.assertEqual(m.field_voice_notebook("fui ao mercado")["activities"], [])

    def test_18_tray_label_qr(self):
        r = m.tray_label_qr("alface", "2026-01-01", "cuidador_1", "bandeja_9",
                            today="2026-01-11")
        self.assertEqual(r["level"], "green"); self.assertEqual(r["age_days"], 10)
        self.assertIn("BANDEJA", r["qr_payload"])
        future = m.tray_label_qr("alface", "2026-02-01", "c1", "b1",
                                 today="2026-01-11")
        self.assertEqual(future["level"], "red")

    def test_19_harvest_window_needs_official_source(self):
        r = m.harvest_window_plan("tomate", "2026-01-10", "2026-01-12")
        self.assertEqual(r["level"], "yellow"); self.assertFalse(r["relay_as_fact"])
        r = m.harvest_window_plan(
            "tomate", "2026-01-10", "2026-01-12",
            forecast=[{"date": "2026-01-10", "rain_mm": 20},
                      {"date": "2026-01-11", "rain_mm": 0}],
            official_source="INMET (fonte oficial informada pelo dono)")
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["suggested_days"], ["2026-01-11"])

    def test_20_farm_map_plan_overlaps_and_hints(self):
        r = m.farm_map_plan([
            {"name": "talhao_1", "kind": "talhao", "x": 0, "y": 0, "w": 2, "h": 2},
            {"name": "talhao_2", "kind": "talhao", "x": 1, "y": 1, "w": 2, "h": 2}])
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["overlaps"], [["talhao_2", "talhao_1"]])
        self.assertTrue(any("agua" in h for h in r["hints"]))

    def test_21_rain_log_report(self):
        r = m.rain_log_report([{"mm": 10, "photo_confirmed": True},
                               {"mm": 0, "photo_confirmed": True},
                               {"mm": 0, "photo_confirmed": False},
                               {"mm": 5, "photo_confirmed": True}])
        self.assertEqual(r["total_mm"], 15.0)
        self.assertEqual(r["longest_dry_streak_days"], 2)
        self.assertEqual(r["level"], "yellow")

    def test_22_fair_packing_list_from_history(self):
        r = m.fair_packing_list([
            {"alface": {"brought": 20, "sold": 18}, "tomate": {"brought": 10, "sold": 5}},
            {"alface": {"brought": 20, "sold": 20}, "tomate": {"brought": 10, "sold": 7}}],
            stock={"alface": 15})
        packing = {p["product"]: p for p in r["packing"]}
        self.assertEqual(packing["alface"]["suggested_qty"], 15)  # limitado ao estoque
        self.assertEqual(packing["tomate"]["avg_sold_per_fair"], 6.0)
        self.assertEqual(m.fair_packing_list([])["level"], "yellow")

    def test_23_seed_exchange_log_codes_only(self):
        r = m.seed_exchange_log([
            {"giver_code": "vizinho_a", "receiver_code": "vizinho_b",
             "item": "semente de abobora", "qty": 2}])
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["given"], {"vizinho_a": 2})
        real = m.seed_exchange_log([
            {"giver_code": "123.456.789-00", "receiver_code": "vizinho_b",
             "item": "muda", "qty": 1}])
        self.assertEqual(real["level"], "refused")

    def test_24_cost_per_box(self):
        r = m.cost_per_box({"insumos": 200, "transporte": 100}, 50,
                           price_per_box=10)
        self.assertEqual(r["cost_per_box"], 6.0)
        self.assertEqual(r["margin_per_box"], 4.0)
        self.assertEqual(r["break_even_boxes"], 30)
        self.assertEqual(m.cost_per_box({"x": 10}, 0)["level"], "red")

    # Dinheiro 66-71
    def test_66_can_i_buy_shows_month_effect(self):
        r = m.can_i_buy(300, monthly_income=2000, fixed_bills=1200,
                        already_spent=200)
        self.assertEqual(r["free_before"], 600.0)
        self.assertEqual(r["free_after"], 300.0)
        self.assertIn(r["level"], ("green", "yellow")); self.assert_inert(r)
        no = m.can_i_buy(1000, monthly_income=2000, fixed_bills=1500)
        self.assertEqual(no["level"], "red")
        parcelado = m.can_i_buy(1200, 2000, 1200, installments=12)
        self.assertEqual(parcelado["monthly_hit"], 100.0)

    def test_67_savings_goal_piggy(self):
        r = m.savings_goal_piggy("geladeira", 2000, 500, monthly_contribution=250)
        self.assertEqual(r["progress_pct"], 25.0)
        self.assertEqual(r["months_at_this_rate"], 6)
        self.assertEqual(r["milestones_reached"], [25])
        done = m.savings_goal_piggy("geladeira", 2000, 2000)
        self.assertEqual(done["missing"], 0.0)

    def test_68_duplicate_charge_and_forgotten_subscription(self):
        r = m.duplicate_charge_alert([
            {"description": "streaming", "amount": 30, "date": "2026-01-05"},
            {"description": "streaming", "amount": 30, "date": "2026-01-06"},
            {"description": "academia app", "amount": 50, "date": "2026-01-01",
             "recurring": True, "days_since_used": 90}])
        self.assertEqual(len(r["duplicates"]), 1)
        self.assertEqual(len(r["forgotten_subscriptions"]), 1)
        self.assertEqual(r["forgotten_subscriptions"][0]["yearly_cost"], 600.0)
        self.assertTrue(r["cancellation_drafts"]); self.assert_inert(r)
        clean = m.duplicate_charge_alert(
            [{"description": "mercado", "amount": 80, "date": "2026-01-02"}])
        self.assertEqual(clean["level"], "green")

    def test_69_fair_price_check(self):
        r = m.fair_price_check("conserto de geladeira", 900, [400, 450, 500, 420])
        self.assertEqual(r["level"], "yellow")
        self.assertGreaterEqual(r["ratio_to_median"], 1.5)
        fair = m.fair_price_check("conserto", 450, [400, 450, 500, 420])
        self.assertEqual(fair["level"], "green")
        self.assertEqual(m.fair_price_check("x", 100, [90])["level"], "yellow")

    def test_70_debt_diary_ordered_by_interest_no_promise(self):
        r = m.debt_diary_plan([
            {"name_code": "divida_a", "balance": 1000, "monthly_rate_pct": 2,
             "min_payment": 50},
            {"name_code": "divida_b", "balance": 500, "monthly_rate_pct": 10,
             "min_payment": 50}], monthly_available=300)
        self.assertEqual([d["name_code"] for d in r["ordered_debts"]],
                         ["divida_b", "divida_a"])
        self.assertIsNotNone(r["simulated_months"])
        self.assertIn("no promise", r["detail"])
        stuck = m.debt_diary_plan(
            [{"name_code": "divida_c", "balance": 5000, "monthly_rate_pct": 10,
              "min_payment": 10}], monthly_available=100)
        self.assertEqual(stuck["level"], "red")
        self.assertFalse(stuck["payment_covers_interest"])

    def test_71_freelancer_receipt_draft_and_month_total(self):
        r = m.freelancer_receipt_draft(
            "autonomo_1", "cliente_2", "conserto de portao", 250, "2026-01-15",
            month_receipts=[{"amount": 100}, {"amount": 150}])
        self.assertEqual(r["level"], "yellow")  # dono confere antes de emitir
        self.assertEqual(r["month_total"], 500.0)
        self.assertIn("rascunho", r["receipt_draft"]); self.assert_inert(r)
        real = m.freelancer_receipt_draft(
            "123.456.789-00", "cliente_2", "servico", 10, "2026-01-15")
        self.assertEqual(real["level"], "refused")

    def test_weapons_refused_everywhere_sampled(self):
        self.assertEqual(m.shop_showcase(
            [{"name": "arma de fogo", "price": 1, "qty": 1}])["level"], "refused")
        self.assertEqual(m.fair_price_check("bomba", 10, [1, 2, 3])["level"],
                         "refused")


if __name__ == "__main__":
    unittest.main()
