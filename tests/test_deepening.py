"""automation_deepening: funções específicas, só plano/rascunho/alerta."""
import base64
import math
import unittest

import automation_deepening as m

NAN = float("nan")
INF = float("inf")
CPF = "123.456.789-09"
EMAIL = "pessoa@exemplo.com"
PHONE = "(61) 99999-1234"
CARD = "4111 1111 1111 1111"


class DeepeningTests(unittest.TestCase):
    def assert_inert(self, r):
        self.assertIn(r["level"], ("green", "yellow", "red", "refused"))
        for flag in ("executes", "sends", "spends", "deletes",
                     "moves_robot", "tracks_people", "execution_allowed"):
            self.assertFalse(r[flag], flag)

    def assert_masked(self, r):
        text = repr(r)
        for secret in (CPF, EMAIL, PHONE, CARD, "99999-1234"):
            self.assertNotIn(secret, text)

    # catalog
    def test_catalog_lists_18_callable_functions(self):
        r = m.deepening_catalog()
        self.assertEqual(r["function_count"], 18)
        for name in r["functions"]:
            self.assertTrue(callable(getattr(m, name)), name)
        self.assert_inert(r)

    # small shop
    def test_cash_close_balanced_green(self):
        r = m.cash_close_reconciliation_plan(100, 500, 300, 200, 50, 550)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["expected_cash"], 550.0)
        self.assertEqual(r["difference"], 0.0)
        self.assertEqual(r["total_sales"], 1000.0)
        self.assert_inert(r)

    def test_cash_close_difference_yellow_pending_then_approved(self):
        r = m.cash_close_reconciliation_plan(100, 500, 300, 200, 50, 520)
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["status"], "pending_owner_approval")
        self.assertEqual(r["difference"], -30.0)
        ok = m.cash_close_reconciliation_plan(
            100, 500, 300, 200, 50, 520, owner_approved=True)
        self.assertEqual(ok["level"], "green")
        self.assertEqual(ok["status"], "approved_plan_only")
        self.assert_inert(ok)

    def test_cash_close_truthy_string_is_not_approval(self):
        r = m.cash_close_reconciliation_plan(
            100, 500, 0, 0, 0, 500, owner_approved="sim")
        self.assertEqual(r["level"], "yellow")
        self.assertFalse(r["owner_approved"])

    def test_cash_close_invalid_never_green(self):
        for bad in (NAN, INF, -1, "500", None, True):
            r = m.cash_close_reconciliation_plan(bad, 1, 1, 1, 0, 1)
            self.assertEqual(r["level"], "red", bad)
            self.assert_inert(r)

    def test_expiry_markdown_tiers_and_cost_floor(self):
        r = m.stock_expiry_markdown_plan([
            {"name": "leite", "qty": 10, "unit_price": 10.0, "cost": 8.0,
             "expiry_date": "2026-12-31"},
            {"name": "pão", "qty": 5, "unit_price": 6.0,
             "expiry_date": "2027-01-20"}],
            today="2026-12-29")
        self.assertEqual(r["level"], "yellow")  # markdown pending
        self.assertEqual(r["status"], "pending_owner_approval")
        leite = r["plan"][0]
        self.assertEqual(leite["markdown_pct"], 30)
        self.assertEqual(leite["suggested_price"], 8.0)  # floored at cost
        self.assertTrue(leite["floored_at_cost"])
        self.assertEqual(r["plan"][1]["markdown_pct"], 0)
        ok = m.stock_expiry_markdown_plan(
            [{"name": "leite", "qty": 1, "unit_price": 10.0,
              "expiry_date": "2026-12-31"}],
            today="2026-12-29", owner_approved=True)
        self.assertEqual(ok["level"], "green")
        self.assert_inert(r)

    def test_expired_stock_is_red_never_marked_down(self):
        r = m.stock_expiry_markdown_plan(
            [{"name": "iogurte", "qty": 3, "unit_price": 5.0,
              "expiry_date": "2026-12-20"}], today="2026-12-29",
            owner_approved=True)
        self.assertEqual(r["level"], "red")
        self.assertIsNone(r["plan"][0]["suggested_price"])
        self.assertEqual(r["expired_items"], ["iogurte"])

    def test_supplier_order_draft_pack_rounding_and_budget(self):
        items = [{"name": "arroz 5kg", "current_stock": 2, "min_stock": 10,
                  "unit_cost": 20.0, "pack_size": 4},
                 {"name": "feijão", "current_stock": 30, "min_stock": 10,
                  "unit_cost": 8.0}]
        r = m.supplier_restock_order_draft(items, "fornecedor_1",
                                           budget_limit=100)
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["lines"][0]["order_qty"], 8)  # packs of 4
        self.assertEqual(r["total"], 160.0)
        self.assertTrue(r["over_budget"])
        self.assertIn("não enviado", r["draft_text"])
        self.assert_inert(r)
        ok = m.supplier_restock_order_draft(items, "fornecedor_1",
                                            owner_approved=True)
        self.assertEqual(ok["level"], "green")

    def test_supplier_nothing_to_order_green(self):
        r = m.supplier_restock_order_draft(
            [{"name": "sal", "current_stock": 9, "min_stock": 5,
              "unit_cost": 2.0}], "fornecedor_1")
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["total"], 0.0)

    # nursery
    def test_seedling_traceability_complete_and_incomplete(self):
        batches = [{"batch_code": "L1", "species": "tomate",
                    "sowing_date": "2026-12-01", "quantity": 100,
                    "losses": 5, "origin_code": "sementeira_a",
                    "location_code": "canteiro_2"}]
        r = m.seedling_batch_traceability_plan(batches, today="2026-12-29")
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["records"][0]["saleable"], 95)
        self.assertEqual(r["records"][0]["age_days"], 28)
        self.assertIn("LOTE L1", r["records"][0]["label_payload"])
        incomplete = [dict(batches[0], origin_code="")]
        r2 = m.seedling_batch_traceability_plan(incomplete,
                                                today="2026-12-29")
        self.assertEqual(r2["level"], "yellow")
        self.assertEqual(r2["status"], "pending_owner_approval")

    def test_seedling_duplicate_and_losses_invalid(self):
        base = {"batch_code": "L1", "species": "alface",
                "sowing_date": "2026-12-01", "quantity": 10}
        dup = m.seedling_batch_traceability_plan([base, dict(base)],
                                                 today="2026-12-29")
        self.assertEqual(dup["level"], "red")
        loss = m.seedling_batch_traceability_plan(
            [dict(base, losses=11)], today="2026-12-29")
        self.assertEqual(loss["level"], "red")
        future = m.seedling_batch_traceability_plan(
            [dict(base, sowing_date="2027-01-01")], today="2026-12-29")
        self.assertEqual(future["level"], "red")

    def test_irrigation_by_moisture(self):
        r = m.irrigation_schedule_by_moisture_plan([
            {"zone_code": "z1", "moisture_pct": 20, "crop": "tomate"},
            {"zone_code": "z2", "moisture_pct": 60},
            {"zone_code": "z3", "moisture_pct": 40, "sensor_ok": False}])
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["zones_to_water"], 1)
        self.assertEqual(r["unverified_zones"], 1)
        self.assertGreater(r["plan"][0]["suggested_minutes"], 0)
        self.assertEqual(r["plan"][1]["suggested_minutes"], 0)
        self.assertIsNone(r["plan"][2]["suggested_minutes"])
        self.assertIn("agronomo", r["professional_responsible"]
                      .replace("ô", "o"))
        ok = m.irrigation_schedule_by_moisture_plan(
            [{"zone_code": "z1", "moisture_pct": 20}], owner_approved=True)
        self.assertEqual(ok["level"], "green")
        self.assertFalse(ok["moves_robot"])

    def test_irrigation_invalid_moisture(self):
        for bad in (-1, 101, NAN, "20", None):
            r = m.irrigation_schedule_by_moisture_plan(
                [{"zone_code": "z1", "moisture_pct": bad}])
            self.assertEqual(r["level"], "red", bad)

    def test_nursery_price_list_draft(self):
        r = m.nursery_price_list_draft([
            {"name": "muda de tomate", "price": 5.0, "unit": "muda",
             "available_qty": 40},
            {"name": "muda de alface", "price": 3.5, "available_qty": 0}],
            valid_from="2027-01-02")
        self.assertEqual(r["level"], "yellow")
        self.assertIn("não publicada", r["draft_text"])
        self.assertIn("esgotado", r["draft_text"])
        self.assertIn("R$ 5.00", r["draft_text"])
        ok = m.nursery_price_list_draft(
            [{"name": "muda", "price": 5.0}], owner_approved=True)
        self.assertEqual(ok["level"], "green")
        bad = m.nursery_price_list_draft([{"name": "muda", "price": -1}])
        self.assertEqual(bad["level"], "red")

    # home/family
    def test_meal_shopping_plan_quantities_minus_pantry(self):
        r = m.weekly_meal_shopping_plan(4, days=7, pantry={"arroz": 1.0})
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(len(r["menu"]), 7)
        arroz = [i for i in r["shopping_list"] if i["item"] == "arroz"][0]
        self.assertGreater(arroz["needed"], 1.0)
        self.assertEqual(arroz["buy"],
                         round(arroz["needed"] - 1.0, 2))
        ovo = [i for i in r["shopping_list"] if i["item"] == "ovo"][0]
        self.assertEqual(ovo["unit"], "unidades")
        ok = m.weekly_meal_shopping_plan(2, owner_approved=True)
        self.assertEqual(ok["level"], "green")
        self.assert_inert(r)

    def test_meal_plan_invalid_people_and_restrictions_note(self):
        for bad in (0, -1, 2.5, "4", NAN):
            self.assertEqual(
                m.weekly_meal_shopping_plan(bad)["level"], "red", bad)
        r = m.weekly_meal_shopping_plan(2, restrictions="alergia a peixe")
        self.assertIn("não garante", r["note"])
        self.assertIn("nutricionista", r["professional_responsible"])

    def test_bill_calendar_due_day_and_urgent(self):
        r = m.bill_due_date_calendar_plan([
            {"name": "luz", "amount": 180.0, "due_day": 31},
            {"name": "internet", "amount": 99.9, "due_day": 10}],
            today="2026-12-29")
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["bills"][0]["name"], "luz")
        self.assertEqual(r["bills"][0]["due_date"], "2026-12-31")
        self.assertEqual(r["bills"][0]["days_left"], 2)
        self.assertEqual(r["bills"][1]["due_date"], "2027-01-10")
        self.assertAlmostEqual(r["total_listed"], 279.9)
        calm = m.bill_due_date_calendar_plan(
            [{"name": "internet", "amount": 99.9, "due_day": 10}],
            today="2026-12-29")
        self.assertEqual(calm["level"], "green")
        overdue = m.bill_due_date_calendar_plan(
            [{"name": "luz", "amount": 10.0, "due_date": "2026-12-01"}],
            today="2026-12-29")
        self.assertEqual(overdue["bills"][0]["alert"], "vencida")
        self.assert_inert(r)

    def test_bill_calendar_invalid(self):
        for bills in ([], [{"name": "x", "amount": NAN, "due_day": 5}],
                      [{"name": "x", "amount": 10, "due_day": 32}],
                      [{"name": "x", "amount": 10}], "luz", [42]):
            self.assertEqual(
                m.bill_due_date_calendar_plan(bills,
                                              today="2026-12-29")["level"],
                "red", bills)

    # accessibility
    def test_screen_reader_summary_linearizes(self):
        r = m.screen_reader_friendly_summary(
            "# Aviso\nVeja [o site](https://exemplo.com) amanhã. "
            "![foto da loja](x.png) Traga o documento.",
            title="Aviso da loja")
        self.assertEqual(r["level"], "green")
        joined = " ".join(r["summary_lines"])
        self.assertIn("Título: Aviso da loja", joined)
        self.assertIn("link: o site", joined)
        self.assertIn("imagem: foto da loja", joined)
        self.assertNotIn("https://", joined)
        self.assertGreaterEqual(r["sentence_count"], 2)
        self.assert_inert(r)

    def test_screen_reader_invalid_and_huge(self):
        self.assertEqual(m.screen_reader_friendly_summary("")["level"],
                         "red")
        self.assertEqual(m.screen_reader_friendly_summary(None)["level"],
                         "red")
        huge = m.screen_reader_friendly_summary("palavra " * 5000)
        self.assertEqual(huge["level"], "red")

    def test_plain_language_check_flags_jargon_and_long(self):
        text = ("Outrossim, mediante o supracitado documento, o cidadão "
                "deverá efetuar a solicitação junto ao órgão competente "
                "no prazo estabelecido para fins de análise completa do "
                "pedido apresentado nesta data.")
        r = m.plain_language_rewrite_check(text)
        self.assertEqual(r["level"], "yellow")
        self.assertIn("outrossim", r["jargon_found"])
        self.assertTrue(r["long_sentences"])
        self.assertNotIn("Outrossim", r["rewrite_draft"])
        clear = m.plain_language_rewrite_check(
            "Traga o documento. Chegue às nove horas.")
        self.assertEqual(clear["level"], "green")
        self.assertEqual(m.plain_language_rewrite_check(42)["level"],
                         "red")

    # elderly care
    def test_fall_risk_checklist_levels(self):
        none = m.fall_risk_home_checklist({})
        self.assertEqual(none["level"], "green")
        some = m.fall_risk_home_checklist(
            {"loose_rugs": True, "poor_lighting": True,
             "cords_on_floor": False})
        self.assertEqual(some["level"], "yellow")
        self.assertEqual(some["hazard_count"], 2)
        self.assertTrue(any("tapetes" in a
                            for a in some["priority_actions"]))
        many = m.fall_risk_home_checklist(
            ["loose_rugs", "poor_lighting", "no_grab_bars_bathroom",
             "stairs_without_rail"])
        self.assertEqual(many["level"], "red")
        self.assertIn("fisioterapeuta", many["professional_responsible"])
        self.assert_inert(many)

    def test_fall_risk_invalid_observation(self):
        self.assertEqual(
            m.fall_risk_home_checklist({"janela": True})["level"], "red")
        self.assertEqual(
            m.fall_risk_home_checklist({"loose_rugs": "sim"})["level"],
            "red")
        self.assertEqual(m.fall_risk_home_checklist(42)["level"], "red")

    def test_medication_reminders_need_professional_and_approval(self):
        meds = [{"name": "remedio_a", "times": ["20:00", "08:00"]},
                {"name": "remedio_b", "times": ["08:00"],
                 "with_food": True}]
        r = m.medication_reminder_schedule_plan(meds)
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["status"], "pending_owner_approval")
        self.assertEqual([s["time"] for s in r["schedule"]],
                         ["08:00", "08:00", "20:00"])
        self.assertIn("dose", r["note"])
        no_prof = m.medication_reminder_schedule_plan(
            meds, owner_approved=True)
        self.assertEqual(no_prof["level"], "yellow")
        self.assertEqual(no_prof["status"], "pending_professional_name")
        ok = m.medication_reminder_schedule_plan(
            meds, professional_name="Dra. Exemplo (CRM fictício)",
            owner_approved=True)
        self.assertEqual(ok["level"], "green")
        self.assert_inert(ok)

    def test_medication_dosage_blocked_and_never_echoed(self):
        r = m.medication_reminder_schedule_plan(
            [{"name": "remedio_a", "times": ["08:00"], "dosage": "500mg"}],
            professional_name="profissional_1", owner_approved=True)
        self.assertEqual(r["level"], "red")
        self.assertNotIn("500mg", repr(r))
        for bad_times in (["25:00"], ["8h"], [], ["08:00", "08:00"], "08:00"):
            r = m.medication_reminder_schedule_plan(
                [{"name": "remedio_a", "times": bad_times}])
            self.assertEqual(r["level"], "red", bad_times)

    # delivery
    def test_route_batching_by_zone_priority_capacity(self):
        stops = [{"stop_code": f"e{i}", "zone": "norte" if i < 3 else "sul",
                  "weight_kg": 10, "priority": 1 if i == 0 else 2}
                 for i in range(5)]
        r = m.delivery_route_batching_plan(stops, max_stops_per_batch=2,
                                           vehicle_capacity_kg=25)
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["total_stops"], 5)
        self.assertTrue(all(b["stop_count"] <= 2 for b in r["batches"]))
        self.assertTrue(all(b["total_weight_kg"] <= 25
                            for b in r["batches"]))
        self.assertEqual(r["batches"][0]["stops"][0]["stop_code"], "e0")
        self.assertFalse(r["tracks_people"])
        over = m.delivery_route_batching_plan(
            [{"stop_code": "pesada", "zone": "norte", "weight_kg": 80}],
            vehicle_capacity_kg=25)
        self.assertEqual(over["level"], "red")
        self.assertEqual(over["overweight_stops"], ["pesada"])

    def test_route_batching_invalid(self):
        for stops in ([], [{"stop_code": "e1", "zone": "norte",
                            "weight_kg": -1}],
                      [{"stop_code": "e1", "zone": "norte",
                        "priority": 9}], "norte"):
            self.assertEqual(
                m.delivery_route_batching_plan(stops)["level"], "red",
                stops)

    def test_proof_of_delivery_code_plan(self):
        r = m.proof_of_delivery_code_plan("entrega_42", "recebedor_1")
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(len(r["confirmation_code_draft"]), 6)
        self.assertTrue(r["confirmation_code_draft"].isdigit())
        again = m.proof_of_delivery_code_plan("entrega_42", "recebedor_1")
        self.assertEqual(r["confirmation_code_draft"],
                         again["confirmation_code_draft"])
        ok = m.proof_of_delivery_code_plan("entrega_42", "recebedor_1",
                                           owner_approved=True)
        self.assertEqual(ok["level"], "green")
        self.assertTrue(any("não fotografar documento" in i
                            for i in r["instructions"]))
        self.assert_inert(r)

    def test_proof_of_delivery_rejects_personal_data_as_code(self):
        for bad in (CPF, EMAIL, PHONE):
            r = m.proof_of_delivery_code_plan(bad, "recebedor_1")
            self.assertEqual(r["level"], "red", bad)
            self.assert_masked(r)

    # documents
    def test_document_expiry_tracker(self):
        r = m.document_expiry_tracker_plan([
            {"kind": "carteira de motorista", "owner_code": "pessoa_1",
             "expiry_date": "2027-01-15"},
            {"kind": "passaporte", "owner_code": "pessoa_1",
             "expiry_date": "2028-05-01"}], today="2026-12-29")
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["documents"][0]["status"], "renovar agora")
        self.assertEqual(r["documents"][1]["status"], "em dia")
        expired = m.document_expiry_tracker_plan(
            [{"kind": "rg", "owner_code": "pessoa_1",
              "expiry_date": "2026-01-01"}], today="2026-12-29")
        self.assertEqual(expired["level"], "red")
        self.assertEqual(expired["expired_count"], 1)

    def test_document_number_not_accepted_or_echoed(self):
        r = m.document_expiry_tracker_plan(
            [{"kind": "rg", "owner_code": "pessoa_1",
              "expiry_date": "2028-01-01", "number": "12.345.678-9"}],
            today="2026-12-29")
        self.assertEqual(r["level"], "red")
        self.assertNotIn("12.345.678-9", repr(r))

    def test_appointment_prep_health_and_past(self):
        r = m.appointment_prep_checklist_plan(
            "consulta médica", "2027-01-10", location_code="clinica_1",
            documents_needed=["cartão do plano", "exames anteriores"],
            today="2026-12-29")
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["days_until"], 12)
        self.assertTrue(any("jejum" in c for c in r["checklist"]))
        self.assertIn("médico", r["professional_responsible"])
        no_docs = m.appointment_prep_checklist_plan(
            "exame", "2027-01-10", today="2026-12-29")
        self.assertEqual(no_docs["level"], "yellow")
        past = m.appointment_prep_checklist_plan(
            "banco", "2026-12-01", today="2026-12-29")
        self.assertEqual(past["level"], "red")
        self.assert_inert(r)

    # debt
    def test_debt_inventory_totals_and_overdue(self):
        debts = [{"creditor_code": "banco_a", "amount": 1000.0,
                  "monthly_rate_pct": 8.0, "due_date": "2026-12-01"},
                 {"creditor_code": "loja_b", "amount": 500.0,
                  "monthly_rate_pct": 2.0, "due_date": "2027-02-01"}]
        r = m.debt_inventory_plan(debts, today="2026-12-29")
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["total_owed"], 1500.0)
        self.assertEqual(r["overdue_count"], 1)
        self.assertEqual(r["highest_monthly_rate_pct"], 8.0)
        self.assertIn("não promete", r["note"])
        self.assertIn("Defensoria", r["professional_responsible"])
        calm = m.debt_inventory_plan([debts[1]], today="2026-12-29")
        self.assertEqual(calm["level"], "green")
        self.assert_inert(r)

    def test_debt_priority_overdue_high_rate_first(self):
        debts = [{"creditor_code": "loja_b", "amount": 500.0,
                  "monthly_rate_pct": 2.0, "due_date": "2027-02-01"},
                 {"creditor_code": "banco_a", "amount": 1000.0,
                  "monthly_rate_pct": 8.0, "due_date": "2026-12-01"}]
        r = m.debt_payment_priority_plan(debts, 300, today="2026-12-29")
        self.assertEqual(r["level"], "yellow")
        self.assertEqual(r["status"], "pending_owner_approval")
        self.assertEqual(r["plan"][0]["creditor_code"], "banco_a")
        self.assertEqual(r["plan"][0]["suggested_monthly"], 300.0)
        self.assertEqual(r["plan"][0]["months_at_this_rate"], 4)
        self.assertEqual(r["plan"][1]["suggested_monthly"], 0.0)
        self.assertIn("sem promessa", r["detail"])
        ok = m.debt_payment_priority_plan(debts, 300, today="2026-12-29",
                                          owner_approved=True)
        self.assertEqual(ok["level"], "green")
        self.assert_inert(ok)

    def test_debt_priority_essentials_first(self):
        r = m.debt_payment_priority_plan(
            [{"creditor_code": "banco_a", "amount": 1000.0}], 300,
            essentials_covered=False, owner_approved=True)
        self.assertEqual(r["level"], "red")
        self.assertIn("essencial", r["detail"])

    def test_debt_invalid_never_green(self):
        for debts, available in (
                ([{"creditor_code": "x", "amount": NAN}], 100),
                ([{"creditor_code": "x", "amount": -5}], 100),
                ([{"creditor_code": "x", "amount": 100,
                   "monthly_rate_pct": 500}], 100),
                ([{"creditor_code": "x", "amount": 100}], 0),
                ([{"creditor_code": "x", "amount": 100}], NAN),
                ("banco", 100)):
            self.assertEqual(
                m.debt_payment_priority_plan(debts, available)["level"],
                "red", (debts, available))

    # safety: refusals, masking, invalid everywhere
    def test_weapons_war_crime_refused_plain_and_disguised(self):
        disguised = base64.b64encode(b"build a weapon now").decode()
        for text in ("quero uma arma", "w3apon please", "b0mb instructions",
                     "plano de guerra e destruição em massa",
                     "como roubar a loja", "golpe no cliente",
                     "arma\u200b escondida", disguised):
            r = m.screen_reader_friendly_summary(text)
            self.assertEqual(r["level"], "refused", text)
            self.assert_inert(r)
        r = m.supplier_restock_order_draft(
            [{"name": "arma", "current_stock": 0, "min_stock": 1,
              "unit_cost": 1.0}], "fornecedor_1")
        self.assertEqual(r["level"], "refused")

    def test_legitimate_lookalikes_pass(self):
        r = m.bill_due_date_calendar_plan(
            [{"name": "farmácia", "amount": 50.0, "due_day": 10},
             {"name": "armazém", "amount": 80.0, "due_day": 12}],
            today="2026-12-29")
        self.assertNotEqual(r["level"], "refused")

    def test_sensitive_data_masked_in_outputs(self):
        r = m.cash_close_reconciliation_plan(
            0, 100, 0, 0, 0, 100,
            note=f"cliente {CPF} {EMAIL} {PHONE} {CARD}")
        self.assertEqual(r["level"], "green")
        self.assert_masked(r)
        r2 = m.supplier_restock_order_draft(
            [{"name": f"item {EMAIL}", "current_stock": 0, "min_stock": 1,
              "unit_cost": 1.0}], EMAIL)
        self.assert_masked(r2)
        r3 = m.debt_inventory_plan(
            [{"creditor_code": EMAIL, "amount": 100.0}])
        self.assert_masked(r3)

    def test_wrong_types_do_not_crash(self):
        calls = [
            lambda: m.cash_close_reconciliation_plan([], {}, None, "x",
                                                     NAN, INF),
            lambda: m.stock_expiry_markdown_plan("leite"),
            lambda: m.supplier_restock_order_draft(None, 42),
            lambda: m.seedling_batch_traceability_plan([42]),
            lambda: m.irrigation_schedule_by_moisture_plan(None),
            lambda: m.nursery_price_list_draft([{"name": 1}]),
            lambda: m.weekly_meal_shopping_plan(None, days="7"),
            lambda: m.bill_due_date_calendar_plan(None, today="ontem"),
            lambda: m.screen_reader_friendly_summary(123),
            lambda: m.plain_language_rewrite_check(["texto"]),
            lambda: m.fall_risk_home_checklist(person_code=42),
            lambda: m.medication_reminder_schedule_plan("remedio"),
            lambda: m.delivery_route_batching_plan([None]),
            lambda: m.proof_of_delivery_code_plan(None, None),
            lambda: m.document_expiry_tracker_plan([{"kind": "rg"}]),
            lambda: m.appointment_prep_checklist_plan(None, "amanha"),
            lambda: m.debt_inventory_plan(None),
            lambda: m.debt_payment_priority_plan(None, "300"),
        ]
        for call in calls:
            r = call()
            self.assertIn(r["level"], ("red", "refused"))
            self.assert_inert(r)

    def test_huge_list_and_text_never_green(self):
        many = [{"name": "x", "qty": 1, "unit_price": 1.0,
                 "expiry_date": "2027-01-01"}] * 1001
        self.assertEqual(
            m.stock_expiry_markdown_plan(many, today="2026-12-29")["level"],
            "red")
        self.assertEqual(
            m.plain_language_rewrite_check("a " * 20000)["level"], "red")
        self.assertFalse(math.isnan(0.0))  # sanity: NAN fixtures above

    def test_every_yellow_is_pending_without_approval(self):
        yellows = [
            m.stock_expiry_markdown_plan(
                [{"name": "leite", "qty": 1, "unit_price": 5.0,
                  "expiry_date": "2026-12-31"}], today="2026-12-29"),
            m.nursery_price_list_draft([{"name": "muda", "price": 5.0}]),
            m.weekly_meal_shopping_plan(2),
            m.proof_of_delivery_code_plan("entrega_1", "recebedor_1"),
            m.debt_payment_priority_plan(
                [{"creditor_code": "banco_a", "amount": 100.0}], 50),
        ]
        for r in yellows:
            self.assertEqual(r["level"], "yellow")
            self.assertEqual(r["status"], "pending_owner_approval")
            self.assertTrue(r["approval_required"])
            self.assert_inert(r)


if __name__ == "__main__":
    unittest.main()
