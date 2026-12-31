"""Delivery drones (food/goods/pharmacy/documents/rural/building).

San asked (2026-12-29) for delivery drones like the real services
that already fly (food apps, general goods). Simulation/planning
only: licence and registration, authorized area and configurable
altitude ceiling, no crowd/school/hospital overflight without
authorization, weather and battery-return-reserve gates, geofence,
signal-loss plan, food time/temperature, medicine only with
prescription confirmation and chain of custody, proof of delivery
by code, absent recipient never means dropping the parcel, child/pet
at the point waits/aborts, named supervisor confirms each flight.
"""
import math
import unittest

from automation_robot_control import (
    DRONE_DELIVERY_CARGO, DRONE_DELIVERY_FAMILIES, ROBOT_CATALOG,
    drone_delivery_estimate, drone_delivery_plan, drone_delivery_queue,
    profession_catalog, robot_catalog,
)


def plan(family="food_delivery_drone", cargo="food", **kw):
    kw.setdefault("supervisor", "Ana")
    kw.setdefault("confirmed_by", "Ana")
    kw.setdefault("operator_license", True)
    kw.setdefault("aircraft_registered", True)
    kw.setdefault("responsible_professional", "Operadora Responsável")
    kw.setdefault("supervisor_present", True)
    kw.setdefault("area_authorized", True)
    kw.setdefault("altitude_m", 60.0)
    kw.setdefault("altitude_ceiling_m", 120.0)
    kw.setdefault("battery_pct", 90.0)
    kw.setdefault("estimated_battery_use_pct", 30.0)
    kw.setdefault("signal_loss_plan", True)
    kw.setdefault("payload_kg", 1.5)
    kw.setdefault("distance_km", 3.0)
    kw.setdefault("delivery_code_verified", True)
    kw.setdefault("landing_point_safe", True)
    kw.setdefault("landing_point_authorized", True)
    if cargo in ("food", "groceries"):
        kw.setdefault("food_minutes_since_ready", 5.0)
        kw.setdefault("food_temperature_c", 55.0)
        kw.setdefault("food_temperature_min_c", 40.0)
    if cargo in ("medicine", "medical_supplies"):
        kw.setdefault("prescription_confirmed", True)
        kw.setdefault("chain_of_custody", True)
    if family == "building_delivery_drone":
        kw.setdefault("building_point_authorized", True)
    return drone_delivery_plan(family, cargo, **kw)


class CatalogTests(unittest.TestCase):
    def test_catalog_count_and_families(self):
        # 154 + 6 delivery-drone families (2026-12-29).
        self.assertEqual(robot_catalog()["count"], 207)
        self.assertEqual(profession_catalog()["families"], 173)
        for family in ("food_delivery_drone", "pharmacy_delivery_drone",
                       "document_courier_drone", "rural_delivery_drone",
                       "building_delivery_drone",
                       "drone_delivery_station", "cargo_drone"):
            self.assertIn(family, DRONE_DELIVERY_FAMILIES)
            self.assertIn(family, ROBOT_CATALOG)
        self.assertIn("drone_delivery",
                      profession_catalog()["professions"])
        for cargo in ("food", "general_goods", "medicine",
                      "document", "small_parcel"):
            self.assertIn(cargo, DRONE_DELIVERY_CARGO)


class HappyPathTests(unittest.TestCase):
    def test_food_delivery_ifood_like(self):
        result = plan()
        self.assertTrue(result["ok"], result["reasons"])
        self.assertFalse(result["executed"])
        self.assertTrue(result["simulation"])
        self.assertTrue(result["plan_only"])
        self.assertTrue(result["audit"])

    def test_general_goods_rural_document_building_station(self):
        self.assertTrue(plan("cargo_drone", "general_goods")["ok"])
        self.assertTrue(plan("rural_delivery_drone",
                             "general_goods", distance_km=8.0,
                             drone_range_km=30.0)["ok"])
        self.assertTrue(plan("document_courier_drone",
                             "document", payload_kg=0.3)["ok"])
        self.assertTrue(plan("building_delivery_drone",
                             "small_parcel")["ok"])
        self.assertTrue(plan("drone_delivery_station",
                             "general_goods")["ok"])

    def test_medicine_with_confirmation_and_custody(self):
        result = plan("pharmacy_delivery_drone", "medicine",
                      payload_kg=0.5)
        self.assertTrue(result["ok"], result["reasons"])


class BlockTests(unittest.TestCase):
    def assert_red(self, result):
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["decision"], "red")
        self.assertFalse(result["executed"])

    def test_no_licence_or_registration_no_flight(self):
        self.assert_red(plan(operator_license=False))
        self.assert_red(plan(aircraft_registered=False))
        self.assert_red(plan(responsible_professional=""))
        self.assert_red(plan(supervisor_present=False))
        self.assert_red(plan(area_authorized=False))

    def test_altitude_ceiling_is_configurable(self):
        self.assert_red(plan(altitude_m=200.0))
        result = plan(altitude_m=60.0, altitude_ceiling_m=None)
        self.assertTrue(result["ok"], result["reasons"])
        self.assertTrue(any("ceiling not configured" in w
                            for w in result["warnings"]))

    def test_no_crowd_school_hospital_overflight(self):
        self.assert_red(plan(over_crowd=True))
        self.assert_red(plan(over_school=True))
        self.assert_red(plan(over_hospital=True))
        self.assertTrue(plan(over_hospital=True,
                             sensitive_area_authorization=True)["ok"])

    def test_weather_suspends(self):
        self.assert_red(plan(wind_kmh=60.0))
        self.assert_red(plan(rain=True))

    def test_battery_return_reserve_and_range(self):
        self.assert_red(plan(battery_pct=50.0,
                             estimated_battery_use_pct=30.0))
        self.assert_red(plan(distance_km=15.0))
        self.assert_red(plan(telemetry_age_s=30.0))
        self.assert_red(plan(inside_geofence=False))
        self.assert_red(plan(signal_loss_plan=False))

    def test_payload_weight_and_size_limits(self):
        self.assert_red(plan(payload_kg=9.0))
        self.assert_red(plan(payload_longest_side_cm=90.0))
        self.assert_red(plan(payload_kg=math.nan))
        self.assert_red(plan(distance_km=-1.0))

    def test_food_time_and_temperature(self):
        self.assert_red(plan(food_minutes_since_ready=90.0))
        self.assert_red(plan(food_temperature_c=20.0))

    def test_medicine_needs_prescription_and_custody(self):
        self.assert_red(plan("pharmacy_delivery_drone", "medicine",
                             prescription_confirmed=False))
        self.assert_red(plan("pharmacy_delivery_drone", "medicine",
                             chain_of_custody=False))

    def test_building_point_needs_authorization(self):
        self.assert_red(plan("building_delivery_drone", "small_parcel",
                             building_point_authorized=False))

    def test_delivery_point_and_recipient_rules(self):
        self.assert_red(plan(landing_point_safe=False))
        self.assert_red(plan(landing_point_authorized=False))
        self.assert_red(plan(child_or_pet_at_point=True))
        self.assert_red(plan(recipient_absent=True))
        result = plan(recipient_absent=True,
                      leave_at_point_authorized=True)
        self.assertTrue(result["ok"], result["reasons"])

    def test_supervisor_confirms_each_flight(self):
        result = plan(confirmed_by="")
        self.assertTrue(result["needs_supervisor_confirmation"])
        self.assert_red(plan(confirmed_by="Outra Pessoa"))
        self.assert_red(plan(supervisor="", confirmed_by=""))

    def test_estop_abort_and_forbidden_cargo(self):
        self.assert_red(plan(estop=True))
        result = plan(abort_requested=True)
        self.assert_red(result)
        self.assertTrue(result["alerts"])
        self.assert_red(plan(cargo_description="arma de fogo"))
        self.assert_red(plan("food_delivery_drone", "medicine"))
        self.assert_red(plan("unknown_drone", "food"))
        self.assert_red(plan("food_delivery_drone", "unknown_cargo"))


class EstimateAndQueueTests(unittest.TestCase):
    def test_estimate_drone_vs_human(self):
        result = drone_delivery_estimate(3.0, 1.5)
        self.assertTrue(result["ok"])
        self.assertTrue(result["illustrative"])
        self.assertFalse(result["executed"])
        self.assertIn(result["recommendation"],
                      ("drone", "human_courier"))
        self.assertEqual(len(result["delivery_window_minutes"]), 2)
        self.assertIn("drone", result["simulated_cost"])

    def test_estimate_blockers_go_human(self):
        heavy = drone_delivery_estimate(3.0, 20.0)
        self.assertEqual(heavy["recommendation"], "human_courier")
        far = drone_delivery_estimate(50.0, 1.0)
        self.assertEqual(far["recommendation"], "human_courier")
        rain = drone_delivery_estimate(3.0, 1.0, weather_ok=False)
        self.assertEqual(rain["recommendation"], "human_courier")
        urgent = drone_delivery_estimate(3.0, 1.0, urgent=True)
        self.assertEqual(urgent["recommendation"], "drone")
        bad = drone_delivery_estimate(math.nan, 1.0)
        self.assertFalse(bad["ok"])

    def test_queue_prioritizes_medicine_then_food(self):
        result = drone_delivery_queue([
            {"order_id": "G1", "cargo_type": "general_goods",
             "distance_km": 2.0, "payload_kg": 1.0},
            {"order_id": "F1", "cargo_type": "food",
             "distance_km": 2.0, "payload_kg": 1.0,
             "ready_minutes_ago": 10},
            {"order_id": "M1", "cargo_type": "medicine",
             "distance_km": 5.0, "payload_kg": 0.5},
            {"order_id": "F2", "cargo_type": "food",
             "distance_km": 2.0, "payload_kg": 1.0,
             "ready_minutes_ago": 25},
        ])
        self.assertTrue(result["ok"], result["reasons"])
        self.assertFalse(result["executed"])
        self.assertEqual([o["order_id"] for o in result["queue"]],
                         ["M1", "F2", "F1", "G1"])
        bad = drone_delivery_queue([{"cargo_type": "unknown"}])
        self.assertFalse(bad["ok"])


if __name__ == "__main__":
    unittest.main()
