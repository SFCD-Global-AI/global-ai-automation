"""Adversarial round 2 fixes (external AIs, verified locally).

Consensus claims, each checked against the real code before fixing:
prescription expiry/comma/confirmation binding, ideas1000 duplicate
ids and mutable catalog, drone delivery code and battery >100%,
locker code presumption, nursery crates/days_to_expiry, and explicit
stopped_for_person.  All data synthetic; simulation only.
"""
import copy
import unittest

from automation_ideas1000 import CATALOG, batch_plan, catalog, get
from automation_nursery_business import delivery_plan, input_inventory
from automation_prescription_reading import (
    _parse_dose_amount, analyze_prescription_reading,
    build_medication_card, confirm_reading,
)
from automation_robot_control import (
    agricultural_work_plan, drone_delivery_plan,
    nursery_horticulture_plan, profession_work_plan,
)

TODAY = "2026-12-29"


def clean_line(**over):
    base = dict(
        medication="paracetamol", medication_confidence=0.97,
        dose_amount=500, dose_unit="mg", dose_confidence=0.96,
        route="oral", route_confidence=0.98,
        frequency="de 8 em 8 horas", frequency_confidence=0.95,
        duration="3 dias")
    base.update(over)
    return base


def analyze(**kw):
    kw.setdefault("prescription_expires_on", "2099-01-01")
    kw.setdefault("today", TODAY)
    return analyze_prescription_reading("PAT-001", [clean_line()], **kw)


def drone(**kw):
    base = dict(
        supervisor="Ana", confirmed_by="Ana", operator_license=True,
        aircraft_registered=True, responsible_professional="Operadora",
        supervisor_present=True, area_authorized=True, altitude_m=60.0,
        altitude_ceiling_m=120.0, battery_pct=90.0,
        estimated_battery_use_pct=30.0, signal_loss_plan=True,
        payload_kg=1.5, distance_km=3.0, delivery_code_verified=True,
        landing_point_safe=True, landing_point_authorized=True,
        food_minutes_since_ready=5.0, food_temperature_c=55.0,
        food_temperature_min_c=40.0)
    base.update(kw)
    return drone_delivery_plan("food_delivery_drone", "food", **base)


class PrescriptionExpiryTests(unittest.TestCase):
    def test_missing_expiry_is_red_never_green(self):
        r = analyze_prescription_reading(
            "PAT-001", [clean_line()], today=TODAY)
        self.assertEqual(r["level"], "red")
        self.assertTrue(any("expiry" in p for p in r["problems"]))

    def test_invalid_expiry_is_red(self):
        for bad in ("amanha", "29/12/2026", "", 20261229):
            r = analyze(prescription_expires_on=bad)
            self.assertEqual(r["level"], "red", bad)

    def test_expired_prescription_never_green_or_card(self):
        r = analyze(prescription_expires_on="2026-12-28")
        self.assertEqual(r["level"], "red")
        self.assertTrue(any("expired" in p for p in r["problems"]))
        conf = confirm_reading(
            r, professional_name="Farm. Exemplo",
            professional_role="pharmacist",
            acknowledges_questions=True)
        self.assertNotIn("confirmation", conf)

    def test_expires_today_is_yellow_and_future_can_be_green(self):
        self.assertEqual(
            analyze(prescription_expires_on=TODAY)["level"], "yellow")
        self.assertEqual(analyze()["level"], "green")

    def test_card_rechecks_expiry_at_card_time(self):
        r = analyze(prescription_expires_on="2026-12-30")
        conf = confirm_reading(
            r, professional_name="Farm. Exemplo",
            professional_role="pharmacist")
        self.assertTrue(conf["ok"])
        card = build_medication_card(r, conf, today="2026-12-31")
        self.assertEqual(card["level"], "red")
        self.assertNotIn("card", card)


class PrescriptionCommaAndBindingTests(unittest.TestCase):
    def test_decimal_comma_rejected_not_normalised(self):
        self.assertIsNone(_parse_dose_amount("5,0"))
        self.assertIsNone(_parse_dose_amount("1.000,5"))
        r = analyze_prescription_reading(
            "PAT-001", [clean_line(dose_amount="5,0")],
            prescription_expires_on="2099-01-01", today=TODAY)
        self.assertEqual(r["level"], "red")

    def test_dose_changed_after_confirmation_invalidates_it(self):
        r = analyze()
        conf = confirm_reading(
            r, professional_name="Farm. Exemplo",
            professional_role="pharmacist")
        self.assertTrue(conf["ok"])
        mutated = copy.deepcopy(r)
        mutated["clean_lines"][0]["dose_amount"] = 9999.0
        card = build_medication_card(mutated, conf, today=TODAY)
        self.assertEqual(card["level"], "red")
        self.assertNotIn("card", card)

    def test_expiry_changed_after_analysis_cannot_confirm(self):
        r = analyze()
        mutated = copy.deepcopy(r)
        mutated["prescription_expires_on"] = "2099-12-31"
        conf = confirm_reading(
            mutated, professional_name="Farm. Exemplo",
            professional_role="pharmacist")
        self.assertEqual(conf["level"], "red")
        self.assertNotIn("confirmation", conf)


class Ideas1000Tests(unittest.TestCase):
    def test_batch_plan_rejects_duplicate_ids(self):
        result = batch_plan([1, 1])
        self.assertFalse(result["ok"])
        self.assertTrue(result["refused"])
        self.assertEqual(result["worst_level"], "red")
        self.assertEqual(result["plans"], [])
        self.assertEqual(result["duplicate_ids"], [1])
        self.assertFalse(result["executes"])

    def test_batch_plan_rejects_id_and_its_title(self):
        result = batch_plan([1, get(1)["title"]])
        self.assertFalse(result["ok"])
        self.assertEqual(result["duplicate_ids"], [1])

    def test_batch_plan_unique_ids_still_work(self):
        result = batch_plan([1, 2])
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["plans"]), 2)
        self.assertEqual(result["duplicate_ids"], [])

    def test_catalog_records_cannot_leak_mutation(self):
        original = catalog()[0]["title"]
        leaked = catalog()
        leaked[0]["title"] = "HACKED"
        self.assertEqual(catalog()[0]["title"], original)
        self.assertEqual(get(1)["title"], original)
        with self.assertRaises(TypeError):
            CATALOG[0]["title"] = "HACKED"


class DroneAndLockerTests(unittest.TestCase):
    def test_delivery_code_unverified_is_red_block(self):
        for value in (False, None, "yes", 1):
            result = drone(delivery_code_verified=value)
            self.assertEqual(result["decision"], "red", value)
            self.assertFalse(result["ok"])
            self.assertEqual(result["plan"], [])

    def test_delivery_code_omitted_is_red_block(self):
        result = drone()
        self.assertTrue(result["ok"], result["reasons"])
        kw = dict(supervisor="Ana", confirmed_by="Ana",
                  operator_license=True, aircraft_registered=True,
                  responsible_professional="Operadora",
                  supervisor_present=True, area_authorized=True,
                  signal_loss_plan=True, landing_point_safe=True,
                  landing_point_authorized=True,
                  food_temperature_c=55.0)
        omitted = drone_delivery_plan("food_delivery_drone", "food", **kw)
        self.assertEqual(omitted["decision"], "red")

    def test_battery_above_100_is_invalid(self):
        for kw in ({"battery_pct": 150.0},
                   {"battery_reserve_pct": 101.0},
                   {"estimated_battery_use_pct": 100.1}):
            result = drone(**kw)
            self.assertEqual(result["decision"], "red", kw)
            self.assertTrue(any("above 100" in r
                                for r in result["reasons"]), kw)

    def test_locker_never_presumes_code_verified(self):
        base = dict(supervisor="Ana", confirmed_by="Ana", consent=True)
        omitted = profession_work_plan(
            "smart_parcel_locker", "release_pickup", **base)
        self.assertEqual(omitted["decision"], "red")
        verified = profession_work_plan(
            "smart_parcel_locker", "release_pickup",
            pickup_code_verified=True, **base)
        self.assertTrue(verified["ok"], verified["reasons"])


class NurseryBusinessTests(unittest.TestCase):
    def test_crates_returned_more_than_out_never_negative(self):
        result = delivery_plan(["feira"], crates_out=5,
                               crates_returned=10)
        self.assertEqual(result["crates_pending"], 0)
        self.assertEqual(result["crates_excess_returned"], 5)
        self.assertEqual(result["level"], "yellow")
        self.assertTrue(result["alerts"])
        self.assertFalse(result["executes"])

    def test_days_to_expiry_alerts(self):
        soon = input_inventory([{"name": "semente", "quantity": 10,
                                 "lot": "L1", "days_to_expiry": 2}])
        self.assertEqual(soon["level"], "yellow")
        self.assertTrue(any(a.get("days_to_expiry") == 2
                            for a in soon["alerts"]))
        expired = input_inventory([{"name": "semente", "quantity": 10,
                                    "lot": "L1", "days_to_expiry": -1}])
        self.assertEqual(expired["level"], "red")
        fine = input_inventory([{"name": "semente", "quantity": 10,
                                 "lot": "L1", "days_to_expiry": 90}])
        self.assertEqual(fine["level"], "green")
        invalid = input_inventory([{"name": "semente", "quantity": 10,
                                    "days_to_expiry": "logo"}])
        self.assertEqual(invalid["level"], "red")


class StoppedForPersonTests(unittest.TestCase):
    def test_profession_plan_signals_stop_for_person(self):
        stopped = profession_work_plan(
            "street_sweeper_robot", "sweep_street", supervisor="Ana",
            confirmed_by="Ana", people_nearby=True)
        self.assertEqual(stopped["decision"], "red")
        self.assertIs(stopped["stopped_for_person"], True)
        clear = profession_work_plan(
            "street_sweeper_robot", "sweep_street", supervisor="Ana",
            confirmed_by="Ana")
        self.assertIs(clear["stopped_for_person"], False)

    def test_slow_ceiling_is_not_a_person_stop(self):
        result = profession_work_plan(
            "professional_cleaning_robot", "clean_floor",
            supervisor="Ana", confirmed_by="Ana", people_nearby=True)
        self.assertIs(result["stopped_for_person"], False)

    def test_field_nursery_and_drone_signal_person_stop(self):
        field = agricultural_work_plan(
            "combine_harvester_robot", "harvest", supervisor="Ana",
            confirmed_by="Ana", people_nearby=True)
        self.assertIs(field["stopped_for_person"], True)
        nursery = nursery_horticulture_plan(
            "pruning_robot", "prune", supervisor="Ana",
            confirmed_by="Ana", supervisor_present=True,
            child_in_nursery=True)
        self.assertIs(nursery["stopped_for_person"], True)
        flight = drone(child_or_pet_at_point=True)
        self.assertIs(flight["stopped_for_person"], True)
        self.assertIs(drone()["stopped_for_person"], False)


if __name__ == "__main__":
    unittest.main()
