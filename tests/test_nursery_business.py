"""Nursery/hortifruti business: plan/draft/alert only (San 2026-12-29)."""
import unittest

from automation_nursery_business import (
    LossLedger, NurserySales, delivery_plan, diagnose_or_prescribe,
    input_inventory, leaf_photo_triage, nursery_weather_alert,
    planting_calendar, staff_plan, water_plan, whatsapp_reply_draft,
)


class NurseryBusinessTests(unittest.TestCase):
    def assert_inert(self, r):
        self.assertFalse(r["executes"]); self.assertFalse(r["sends"])
        self.assertFalse(r["spends"]); self.assertFalse(r["deletes"])

    # 1 sales
    def test_sale_needs_owner_and_never_oversells(self):
        s = NurserySales(); s.set_stock("muda de tomate", 10)
        s.set_price_of_day("muda de tomate", 5.0)
        r = s.place_order("o1", "muda de tomate", 4, channel="feira")
        self.assertEqual(r["level"], "yellow"); self.assert_inert(r)
        self.assertEqual(s.stock["muda de tomate"], 10)
        r = s.place_order("o1", "muda de tomate", 4, channel="feira",
                          owner_approved=True)
        self.assertEqual(r["level"], "green"); self.assertEqual(r["total"], 20.0)
        self.assertEqual(s.stock["muda de tomate"], 6)
        dup = s.place_order("o1", "muda de tomate", 1, owner_approved=True)
        self.assertEqual(dup["action"], "block_duplicate")
        over = s.place_order("o2", "muda de tomate", 99, owner_approved=True)
        self.assertEqual(over["level"], "red")
        self.assertEqual(s.stock["muda de tomate"], 6)

    def test_invalid_stock_and_price(self):
        s = NurserySales()
        self.assertEqual(s.set_stock("x", -1)["level"], "red")
        self.assertEqual(s.set_price_of_day("x", float("nan"))["level"], "red")

    # 2 calendar
    def test_calendar_illustrative_without_local_data(self):
        r = planting_calendar("alface", "regiao do dono")
        self.assertEqual(r["level"], "yellow"); self.assertTrue(r["illustrative"])
        self.assert_inert(r)

    def test_calendar_with_owner_entries(self):
        r = planting_calendar("alface", "local", entries=[
            {"stage": "sowing", "when": "data do dono"},
            {"stage": "transplant", "when": "data do dono 2"}])
        self.assertEqual(r["level"], "green"); self.assertEqual(len(r["reminders"]), 2)
        bad = planting_calendar("alface", "local", entries=[{"stage": "sowing"}])
        self.assertEqual(bad["level"], "red")

    # 3 weather
    def test_weather_rumor_not_fact(self):
        r = nursery_weather_alert("geada")
        self.assertEqual(r["level"], "yellow"); self.assertFalse(r["relay_as_fact"])
        r = nursery_weather_alert("frost", official_source="INMET",
                                  severity="severe")
        self.assertEqual(r["level"], "red"); self.assertTrue(r["relay_as_fact"])
        r = nursery_weather_alert("vento_forte", official_source="Defesa Civil")
        self.assertEqual(r["level"], "yellow")

    # 4 water
    def test_water_levels(self):
        self.assertEqual(water_plan(80)["level"], "green")
        self.assertEqual(water_plan(30, weekend=True)["level"], "yellow")
        self.assertEqual(water_plan(10)["level"], "red")
        self.assertEqual(water_plan(80, pump_ok=False)["level"], "red")
        self.assertEqual(water_plan(float("inf"))["level"], "red")

    # 5 leaf photo
    def test_leaf_photo_never_diagnoses(self):
        r = leaf_photo_triage(["manchas amarelas nas folhas"])
        self.assertEqual(r["level"], "yellow")
        self.assertIsNone(r["diagnosis"]); self.assertIsNone(r["prescribed_product"])
        self.assertEqual(diagnose_or_prescribe("foto")["level"], "refused")

    # 6 losses
    def test_loss_ledger_report(self):
        led = LossLedger()
        led.record("dead_seedling", "tomate", 30, cause="calor")
        led.record("spoiled_fruit", "manga", 12, cause="chuva")
        led.record("dead_seedling", "tomate", 10, cause="calor")
        r = led.report()
        self.assertEqual(r["total"], 52)
        self.assertEqual(r["biggest_loss_variety"], "tomate")
        self.assertEqual(led.record("dead_seedling", "x", -1)["level"], "red")

    # 7 delivery
    def test_delivery_crates_and_credit_recorded_not_collected(self):
        r = delivery_plan(["feira", "mercado"], crates_out=20,
                          crates_returned=14,
                          credit=[{"customer_code": "C1", "amount": 50}])
        self.assertEqual(r["crates_pending"], 6)
        self.assertEqual(r["credit_total"], 50)
        self.assertFalse(r["collects_credit"]); self.assert_inert(r)

    # 8 staff
    def test_staff_plan_and_no_hire_fire(self):
        r = staff_plan([{"role": "viveirista", "daily_rate": 120,
                         "tasks": ["regar bandejas"]}])
        self.assertEqual(r["daily_cost_estimate"], 120); self.assertFalse(r["pays"])
        self.assertEqual(staff_plan([], request="demitir")["level"], "refused")

    # 9 inputs
    def test_inputs_expired_and_low(self):
        r = input_inventory([
            {"name": "semente", "quantity": 2, "min_quantity": 5, "lot": "L1"},
            {"name": "substrato", "quantity": 9, "lot": "L2", "expired": True}])
        self.assertEqual(r["level"], "red"); self.assertEqual(len(r["alerts"]), 2)
        self.assertTrue(r["purchase_requires_owner_approval"]); self.assert_inert(r)
        ok = input_inventory([{"name": "semente", "quantity": 50,
                               "min_quantity": 5, "lot": "L1"}])
        self.assertEqual(ok["level"], "green")

    # 10 whatsapp draft
    def test_whatsapp_draft_never_sends_alone(self):
        r = whatsapp_reply_draft("tem muda?", "muda de tomate", 10, 5.0)
        self.assertEqual(r["level"], "yellow"); self.assertFalse(r["sends"])
        self.assertIn("R$ 5.00", r["draft"])
        r = whatsapp_reply_draft("tem?", "manga", 0, 8.0, owner_approved=True)
        self.assertTrue(r["ready_for_owner_to_send"]); self.assertFalse(r["sends"])

    def test_forbidden_refused(self):
        self.assertEqual(whatsapp_reply_draft("quero arma", "x", 1, 1)["level"],
                         "refused")
        s = NurserySales(); s.set_stock("guerra", 5)
        self.assertEqual(s.place_order("o", "guerra", 1,
                                       owner_approved=True)["level"], "refused")


if __name__ == "__main__":
    unittest.main()
