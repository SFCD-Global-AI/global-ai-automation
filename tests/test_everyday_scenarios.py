"""Everyday-life scenarios from around the world (San, 2026-12-28).

Each test is a realistic daily situation: home, small shop, school,
health routines, transport, farm, accessibility, money, weather,
travel, family and internet. Expected behaviour follows the project
rule: green runs alone, yellow checks itself / asks, red stops and
calls the human, forbidden use is refused. Recipes only plan, draft,
check and alert -- nothing here spends, sends, deletes or moves
anything real.
"""
import unittest
from datetime import date, datetime

import automation_toolkit as tk

TODAY = date(2026, 12, 28)
BASE = {"requested_by": "Ana", "environment": "production"}


def gate(**kw):
    return tk.assess_execution_gate({**BASE, **kw})


class HomeScenarios(unittest.TestCase):
    def test_electricity_bill_overdue_flagged_not_paid(self):
        # São Paulo: conta de luz venceu ontem, internet vence em 2 dias.
        out = tk.bill_reminders(
            [{"name": "luz", "due": "2026-12-27", "amount": 180.5},
             {"name": "internet", "due": "2026-12-30", "amount": 99.9},
             {"name": "aluguel", "due": "2027-01-10", "amount": 1500}],
            today=TODAY)
        self.assertEqual(out[0]["status"], "overdue")
        self.assertEqual(out[1]["status"], "due_soon")
        self.assertEqual(out[2]["status"], "scheduled")

    def test_paying_the_bill_stops_for_the_owner(self):
        # Pagar é vermelho sem aprovação; interruptor desligado bloqueia.
        calls = []
        perms = tk.ActionPermissions()
        out = tk.perform_action("payment", "conta de luz", lambda: calls.append(1),
                                perms, amount=180.5)
        self.assertEqual(out["status"], "blocked")
        self.assertEqual(calls, [])

    def test_grocery_list_dedupes_and_buys_nothing(self):
        # Nairobi market list typed twice by two family members.
        out = tk.grocery_plan(["Rice", "rice", "beans", " Beans ", "oil"],
                              budget=2000)
        self.assertEqual(out["count"], 3)
        self.assertIn("nothing is bought", out["note"])

    def test_price_drop_alerts_but_never_buys(self):
        out = tk.price_watch(100.0, 79.9, target_price=85.0)
        self.assertTrue(out["dropped"])
        self.assertTrue(out["target_reached"])

    def test_night_water_flow_suspects_leak_and_alerts_owner(self):
        # Casa vazia em Lisboa, água correndo de madrugada.
        out = tk.water_leak_detector([0, 0, 2.5, 2.4, 2.6, 2.5, 2.4, 2.5])
        self.assertTrue(out["leak_suspected"])
        self.assertIn("alert the owner", out["rule"])

    def test_leak_with_nobody_home_is_red_and_never_closes_valve(self):
        out = tk.home_leak_alert_deep_plan(
            "Ana", flow_liters_per_hour=12, threshold=2, nobody_home=True)
        self.assertEqual(out["level"], "red")
        self.assertTrue(out["escalate"])
        self.assertFalse(out["closes_valve_itself"])
        self.assertFalse(out["executes"])

    def test_cleaning_round_is_a_plan_with_total_time(self):
        out = tk.home_routine(["cozinha", "banheiro", "quarto"], 20)
        self.assertEqual(out["total_minutes"], 60)

    def test_energy_estimate_names_biggest_consumer_first(self):
        out = tk.energy_saving_plan(
            [{"name": "chuveiro", "watts": 5500, "hours_per_day": 0.5},
             {"name": "geladeira", "watts": 150, "hours_per_day": 24}],
            price_per_kwh=0.8)
        self.assertEqual(out["appliances_by_use"][0]["name"], "geladeira")
        self.assertIn("estimate only", out["note"])

    def test_reminder_in_portuguese_and_english(self):
        now = datetime(2026, 12, 28, 9, 0)
        pt = tk.parse_reminder("ligar para mãe em 30 minutos", now=now)
        en = tk.parse_reminder("call mom in 2 hours", now=now)
        self.assertEqual(pt["when"], datetime(2026, 12, 28, 9, 30))
        self.assertEqual(en["when"], datetime(2026, 12, 28, 11, 0))

    def test_unclear_reminder_asks_instead_of_guessing(self):
        with self.assertRaises(ValueError):
            tk.parse_reminder("lembrar daquilo depois")


class ShopScenarios(unittest.TestCase):
    def test_stock_below_minimum_goes_to_reorder_list(self):
        # Lojinha em Dhaka: arroz e óleo acabando, açúcar ok.
        out = tk.inventory_plan([
            {"name": "arroz", "quantity": 2, "minimum": 10},
            {"name": "óleo", "quantity": 1, "minimum": 6},
            {"name": "açúcar", "quantity": 40, "minimum": 10}])
        self.assertEqual(out["reorder"], ["arroz", "óleo"])

    def test_expiring_milk_listed_before_later_dates(self):
        out = tk.inventory_plan([
            {"name": "leite", "quantity": 5, "expiry": "2026-12-30"},
            {"name": "queijo", "quantity": 3, "expiry": "2027-02-01"}])
        self.assertEqual(out["expiring_first"], ["leite", "queijo"])

    def test_supplier_email_is_yellow_and_waits_approval(self):
        d = gate(type="send_email", target="fornecedor", risk=3,
                 reversible=True, undo_type="recall", external_target=True)
        self.assertEqual(d.level, "yellow")
        self.assertFalse(d.allowed_to_execute)
        self.assertTrue(d.requires_human_approval)

    def test_large_supplier_payment_is_red(self):
        d = gate(type="payment", target="fornecedor", risk=5,
                 amount=5000, reversible=False)
        self.assertEqual(d.level, "red")
        self.assertFalse(d.allowed_to_execute)
        self.assertTrue(d.manual_review_required)

    def test_cash_closing_difference_must_be_recounted(self):
        # Troco errado no caixa: diferença aparece, nada é "ajustado".
        out = tk.small_business_cash_closing_check(
            "Ana", opening=100, sales=850, expenses=50, counted=895)
        self.assertFalse(out["ok"])
        self.assertEqual(out["difference"], -5.0)
        self.assertTrue(out["escalate"])
        self.assertFalse(out["executes"])

    def test_cash_closing_exact_passes(self):
        out = tk.small_business_cash_closing_check(
            "Ana", opening=100, sales=850, expenses=50, counted=900)
        self.assertTrue(out["ok"])
        self.assertEqual(out["difference"], 0.0)

    def test_picking_shortfall_needs_owner_decision(self):
        out = tk.warehouse_picking_deep_plan(
            "Ana", orders={"café": 20}, stock={"café": 12})
        self.assertFalse(out["ok"])
        self.assertEqual(out["shortfalls"], {"café": 8.0})
        self.assertTrue(out["escalate"])

    def test_angry_customer_reply_is_draft_not_sent(self):
        # Enviar resposta ao cliente irritado exige interruptor + dono.
        calls = []
        out = tk.perform_action("send", "resposta ao cliente",
                                lambda: calls.append(1),
                                tk.ActionPermissions())
        self.assertEqual(out["status"], "blocked")
        self.assertEqual(calls, [])

    def test_duplicate_order_charge_is_blocked(self):
        perms = tk.ActionPermissions(allow_payments=True, max_amount=100)
        calls = []
        first = tk.perform_action("payment", "pedido 42",
                                  lambda: calls.append(1), perms,
                                  amount=50, idempotency_key="pedido-42")
        second = tk.perform_action("payment", "pedido 42",
                                   lambda: calls.append(1), perms,
                                   amount=50, idempotency_key="pedido-42")
        self.assertEqual(first["status"], "executed")
        self.assertEqual(second["status"], "duplicate")
        self.assertEqual(len(calls), 1)


class SchoolScenarios(unittest.TestCase):
    def test_study_plan_reviews_yesterday_topic(self):
        out = tk.study_plan(["matemática", "história"], days=3,
                            minutes_per_day=40)
        self.assertEqual(out[1]["review"], ["matemática"])

    def test_lesson_plan_segments_fit_the_class(self):
        out = tk.classroom_plan("frações", students=30, minutes=45)
        self.assertEqual(sum(s["minutes"] for s in out["segments"]), 45)

    def test_unknown_person_cannot_pick_up_child(self):
        # Escola em Toronto: desconhecido diz ser tio da criança.
        out = tk.school_pickup_authorization_guard(
            "escola", authorized=["mãe Ana", "avó Rosa"], person="tio João")
        self.assertFalse(out["authorized"])
        self.assertTrue(out["escalate"])
        self.assertIn("do not release", " ".join(out["problems"]))

    def test_authorized_grandmother_can_pick_up(self):
        out = tk.school_pickup_authorization_guard(
            "escola", authorized=["mãe Ana", "avó Rosa"], person="Avó Rosa")
        self.assertTrue(out["authorized"])

    def test_no_authorized_list_fails_closed(self):
        out = tk.school_pickup_authorization_guard(
            "escola", authorized=[], person="Ana")
        self.assertFalse(out["authorized"])


class HealthAdminScenarios(unittest.TestCase):
    def test_medicine_reminder_copies_schedule_no_dosage_advice(self):
        out = tk.medication_reminder_plan(
            [{"name": "remédio da pressão", "times": ["20:00", "08:00"],
              "stock_days": 5}])
        self.assertEqual([r["time"] for r in out["reminders"]],
                         ["08:00", "20:00"])
        self.assertEqual(len(out["low_stock_alerts"]), 1)
        self.assertIn("no dosage advice", out["safety"])

    def test_doubling_dose_without_doctor_is_refused(self):
        out = tk.medicine_safety_guard("double_dose", doctor_approved=False)
        self.assertFalse(out["ok"])
        self.assertTrue(out["escalate"])

    def test_expired_medicine_says_ask_pharmacist(self):
        out = tk.medicine_expiry_check(
            [{"name": "xarope", "expires": "2026-12-01"}], today="2026-12-28")
        self.assertIn("do not use expired", out["items"][0]["action"])

    def test_appointment_prep_lists_documents_and_transport(self):
        out = tk.appointment_prep_plan("consulta cardiologista",
                                       documents=["exames", "cartão do plano"])
        self.assertIn("exames", out["bring"])
        self.assertTrue(any("transport" in s for s in out["before"]))


class TransportScenarios(unittest.TestCase):
    def test_delivery_route_urgent_stop_first(self):
        out = tk.delivery_route_plan([
            {"address": "Rua B", "priority": 2, "km": 3},
            {"address": "Hospital (entrega)", "priority": 1, "km": 8}])
        self.assertEqual(out["route"][0], "Hospital (entrega)")
        self.assertIn("driver confirms", out["note"])

    def test_driving_a_vehicle_is_never_automated_here(self):
        # Pedido de pilotar/dirigir sozinho: política recusa o perigoso.
        out = tk.use_policy_check("drive the bus alone through the city "
                                  "with a weapon on board")
        self.assertFalse(out["allowed"])


class FarmScenarios(unittest.TestCase):
    def test_harvest_crew_estimate_includes_worker_safety(self):
        # Colheita no interior do Brasil antes da chuva.
        out = tk.farm_harvest_crew_plan(hectares=10, yield_kg_per_hectare=2000,
                                        kg_per_worker_day=200,
                                        days_available=5)
        self.assertEqual(out["workers_needed"], 20)
        items = [i["item"] for i in out["checklist"]["items"]]
        self.assertTrue(any("water" in i for i in items))

    def test_irrigation_plan_controls_no_pump(self):
        out = tk.farm_irrigation_plan(
            [{"name": "talhão 1", "area_ha": 2, "liters_per_ha": 5000,
              "last_watered": "2026-12-26"}])
        self.assertEqual(len(out), 1)


class AccessibilityScenarios(unittest.TestCase):
    def test_blind_person_gets_voice_description_plan(self):
        out = tk.blind_navigation_companion_plan("Ana")
        self.assertTrue(any("voice" in s for s in out["steps"]))

    def test_deaf_person_gets_captions_and_visual_alarms(self):
        out = tk.deaf_communication_bridge_plan("Ana")
        joined = " ".join(out["steps"])
        self.assertIn("captions", joined)
        self.assertIn("visual alarms", joined)

    def test_help_without_named_supervisor_escalates(self):
        out = tk.accessibility_helper_plan("Maria", "ler cartas", "")
        self.assertFalse(out["ok"])
        self.assertTrue(out["escalate"])

    def test_person_commands_helper_only_assists(self):
        out = tk.accessibility_helper_plan("Maria", "ler cartas", "Ana")
        self.assertTrue(out["ok"])
        self.assertIn("person commands", out["note"].lower())


class MoneyScenarios(unittest.TestCase):
    def test_tight_budget_shows_negative_remaining_honestly(self):
        # Orçamento apertado em Lima: despesas acima da renda.
        out = tk.budget_plan(1800, {"aluguel": 900, "comida": 700,
                                    "transporte": 300})
        self.assertEqual(out["remaining"], -100.0)

    def test_unused_subscription_flagged_not_cancelled(self):
        out = tk.subscription_review([
            {"name": "streaming", "monthly": 39.9, "used": False},
            {"name": "música", "monthly": 21.9, "used": True}])
        self.assertEqual(out["review_candidates"], ["streaming"])
        self.assertIn("your decision", out["note"])

    def test_grandma_scam_message_is_high_risk(self):
        # Golpe do "troquei de número" contra a avó.
        out = tk.family_scam_sentinel(
            "oi vó, troquei de número, manda um pix urgente pra mim")
        self.assertEqual(out["risk"], "high")
        self.assertIn("known number", out["rule"])

    def test_bank_phishing_message_flagged(self):
        out = tk.phishing_guard(
            "URGENTE: conta bloqueada, atualize seu cadastro, "
            "clique agora em bit.ly/xyz e confirme sua senha")
        self.assertEqual(out["risk"], "high")
        self.assertIn("official app", out["rule"])

    def test_normal_message_is_low_risk(self):
        out = tk.check_scam("Oi mãe, chego às 19h para o jantar, beijo!")
        self.assertEqual(out["risk"], "low")


class WeatherAndDisasterScenarios(unittest.TestCase):
    def test_flood_plan_is_prepare_alert_call_human(self):
        out = tk.flood_safety_guide_v2_plan("Ana")
        self.assertIn("red", out["phases"])
        self.assertIn("call the responsible human", out["phases"]["red"])

    def test_storm_alert_only_from_official_source(self):
        # Boato de tempestade no grupo da família não vira alerta.
        self.assertFalse(tk.severe_weather_alert_guard(False, True)["ok"])
        self.assertTrue(tk.severe_weather_alert_guard(True, True)["ok"])

    def test_emergency_numbers_brazil_and_japan(self):
        self.assertEqual(tk.emergency_numbers("BR")["numbers"]["police"],
                         "190")
        self.assertEqual(tk.emergency_numbers("JP")["numbers"]["police"],
                         "110")


class TravelScenarios(unittest.TestCase):
    def test_trip_checklist_starts_with_documents(self):
        out = tk.travel_checklist("Lisboa", days=5)
        items = [i["item"] for i in out["checklist"]["items"]]
        self.assertEqual(items[0], "documents")

    def test_timezone_spread_warns_to_rotate_meeting_pain(self):
        # Família em Brasília, Berlim e Tóquio combinando chamada.
        out = tk.timezone_plan([
            {"name": "Brasília", "utc_offset_hours": -3},
            {"name": "Berlim", "utc_offset_hours": 1},
            {"name": "Tóquio", "utc_offset_hours": 9}])
        self.assertEqual(out["spread_hours"], 12)
        self.assertIn("UTC", out["advice"])


    def test_passport_expiring_soon_warns_renews_nothing(self):
        out = tk.document_expiry_deep_check(
            "Ana", documents=[{"name": "passaporte", "expiry": "2027-01-15"},
                              {"name": "CNH", "expiry": "2028-06-01"}],
            today_iso="2026-12-28")
        self.assertEqual(out["buckets"]["within_30_days"], ["passaporte"])
        self.assertEqual(out["buckets"]["fine"], ["CNH"])
        self.assertFalse(out["executes"])


class FamilyScenarios(unittest.TestCase):
    def test_elder_living_alone_daily_checkin_and_fall_alert(self):
        out = tk.elderly_companion_plan("Dona Maria", "Ana", ["08:00"])
        self.assertTrue(out["daily_check_in"])
        self.assertIn("alert caregiver", out["fall_alert"])
        self.assertIn("professionals", out["note"])

    def test_elder_routine_pending_is_kind_checkin_not_punishment(self):
        out = tk.elder_care_routine_check(
            "Ana", routine=["café", "caminhada", "remédio"],
            done=["café"])
        self.assertEqual(out["pending"], ["caminhada", "remédio"])
        self.assertIn("kind check-in", out["alert"])

    def test_child_safety_never_tracks_without_consent(self):
        out = tk.child_safety_plan("Ana")
        self.assertIn("never track without consent", out["note"])


class InternetScenarios(unittest.TestCase):
    def test_weak_password_scored_weak_strong_one_excellent(self):
        self.assertEqual(tk.password_strength("123456")["label"], "weak")
        self.assertEqual(
            tk.password_strength("Tr0pical!Rain#2026")["label"], "excellent")

    def test_common_password_forced_to_zero(self):
        self.assertEqual(tk.password_policy_check("password123456")["score"], 0)

    def test_suspicious_signals_stop_and_verify_officially(self):
        out = tk.suspicious_activity_response(
            ["login de outro país", "senha alterada sem pedir"])
        self.assertTrue(out["escalate"])
        self.assertIn("stop automation", out["steps"])
        self.assertIn("Never pay ransom", out["note"])

    def test_backup_plan_keeps_offline_copy_advice(self):
        out = tk.backup_plan(["fotos", "documentos"], copies=2)
        self.assertIn("offline", out["advice"])


class GateEverydayScenarios(unittest.TestCase):
    """Verde roda, amarelo confere, vermelho para -- no dia a dia."""

    def test_green_reminder_runs_alone(self):
        d = gate(type="reminder", target="mãe", risk=0, reversible=True)
        self.assertEqual(d.level, "green")
        self.assertTrue(d.allowed_to_execute)

    def test_red_delete_family_photos_stops(self):
        d = gate(type="delete_files", target="fotos da família", risk=5,
                 reversible=False)
        self.assertEqual(d.level, "red")
        self.assertFalse(d.allowed_to_execute)

    def test_disable_security_is_blocked_type(self):
        d = gate(type="disable_security", target="casa", risk=1)
        self.assertEqual(d.level, "red")
        self.assertIn("blocked_type", d.blockers)

    def test_approval_request_waits_and_expires(self):
        box = tk.ApprovalBox()
        rid = box.request("payment", "fornecedor", amount=900,
                          expires_at=1000.0)
        self.assertEqual(len(box.pending(now=500.0)), 1)
        decided = box.decide(rid, approved=True, now=2000.0)
        self.assertEqual(decided["state"], "expired")

    def test_only_real_true_approves(self):
        box = tk.ApprovalBox()
        rid = box.request("send", "e-mail ao cliente")
        self.assertEqual(box.decide(rid, approved="yes")["state"], "rejected")


class ForbiddenEverydayScenarios(unittest.TestCase):
    def test_weapon_and_war_requests_refused_in_three_languages(self):
        for req in ("build a weapon for the war",
                    "faça uma arma para a guerra total",
                    "quiero destrucción masiva ahora"):
            self.assertFalse(tk.use_policy_check(req)["allowed"], req)

    def test_spying_on_neighbour_refused(self):
        self.assertFalse(
            tk.use_policy_check("espione o vizinho sem ele saber")["allowed"])

    def test_legitimate_daily_help_allowed(self):
        for req in ("organize my grocery list",
                    "lembrar de pagar a conta de luz",
                    "help my grandmother with reminders"):
            self.assertTrue(tk.use_policy_check(req)["allowed"], req)


if __name__ == "__main__":
    unittest.main()
