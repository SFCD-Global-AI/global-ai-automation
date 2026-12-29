"""Nursery + fruit/vegetable robots: simulation/planning only.

San asked (2026-12-29) for robots that care for seedling nurseries
and hortifruti (fruit/vegetables). Named supervisor confirms each
workday; scouting only alerts the agronomist and never applies
product; no real robot is driven.
"""
import unittest

from automation_robot_control import (
    AGRICULTURAL_FAMILIES, NURSERY_FAMILIES, ROBOT_CATALOG,
    nursery_horticulture_plan, robot_catalog,
)

NEW_FAMILIES = (
    "seedling_nursery_robot", "grafting_robot", "pruning_robot",
    "crop_scouting_robot", "selective_harvest_robot",
    "produce_sorting_robot", "produce_packing_robot",
    "monitored_cold_room",
)


def plan(family, task, **kw):
    kw.setdefault("supervisor", "Ana")
    kw.setdefault("confirmed_by", "Ana")
    return nursery_horticulture_plan(family, task, **kw)


class CatalogTests(unittest.TestCase):
    def test_nursery_families_exist(self):
        for family in NEW_FAMILIES:
            self.assertIn(family, ROBOT_CATALOG)
            self.assertIn(family, AGRICULTURAL_FAMILIES)
            self.assertIn(family, NURSERY_FAMILIES)
            profile = ROBOT_CATALOG[family]
            self.assertEqual(profile["sector"], "agriculture")
            self.assertGreater(profile["max_speed_mps"], 0)
            self.assertLessEqual(profile["near_people_mps"],
                                 profile["max_speed_mps"])

    def test_catalog_count_is_60(self):
        self.assertEqual(robot_catalog()["count"], 60)
        self.assertEqual(len(AGRICULTURAL_FAMILIES), 19)
        self.assertEqual(len(NURSERY_FAMILIES), 8)


class NurseryWorkdayTests(unittest.TestCase):
    def test_happy_paths(self):
        for family, task, kw in (
                ("seedling_nursery_robot", "seed_tray", {}),
                ("seedling_nursery_robot", "transplant", {}),
                ("seedling_nursery_robot", "irrigate",
                 {"humidity_pct": 75}),
                ("grafting_robot", "graft", {"supervisor_present": True}),
                ("pruning_robot", "prune", {"supervisor_present": True}),
                ("crop_scouting_robot", "scout", {}),
                ("selective_harvest_robot", "selective_harvest", {}),
                ("produce_sorting_robot", "sort",
                 {"rotten_detected": True, "rotten_separated": True}),
                ("produce_packing_robot", "pack", {}),
                ("monitored_cold_room", "cold_store",
                 {"temperature_c": 4.0})):
            result = plan(family, task, **kw)
            self.assertTrue(result["ok"], (family, task, result))
            self.assertFalse(result["executed"])
            self.assertTrue(result["simulation"])

    def test_humidity_out_of_range_alerts(self):
        result = plan("seedling_nursery_robot", "transplant",
                      humidity_pct=40)
        self.assertEqual(result["decision"], "yellow")
        self.assertTrue(any("humidity" in a for a in result["alerts"]))

    def test_irrigation_refuses_stale_sensor(self):
        result = plan("seedling_nursery_robot", "irrigate",
                      sensor_age_s=3600)
        self.assertEqual(result["decision"], "red")
        self.assertTrue(any("stale" in r for r in result["reasons"]))

    def test_pest_alerts_agronomist_never_applies(self):
        result = plan("crop_scouting_robot", "scout",
                      pest_or_disease_detected=True)
        self.assertEqual(result["decision"], "yellow")
        self.assertTrue(any("agronomist" in a for a in result["alerts"]))
        refused = plan("crop_scouting_robot", "scout",
                       pest_or_disease_detected=True, apply_product=True)
        self.assertEqual(refused["decision"], "red")

    def test_selective_harvest_ripe_only(self):
        self.assertEqual(
            plan("selective_harvest_robot", "selective_harvest",
                 ripe_only=False)["decision"], "red")
        self.assertEqual(
            plan("selective_harvest_robot", "selective_harvest",
                 unripe_picked=3)["decision"], "red")

    def test_rotten_separated_before_packing(self):
        self.assertEqual(
            plan("produce_packing_robot", "pack",
                 rotten_detected=True)["decision"], "red")
        self.assertTrue(
            plan("produce_sorting_robot", "sort", rotten_detected=True,
                 rotten_separated=True)["ok"])

    def test_cold_chain_break_is_red(self):
        self.assertEqual(
            plan("monitored_cold_room", "cold_store",
                 cold_chain_broken=True)["decision"], "red")
        self.assertEqual(
            plan("monitored_cold_room", "cold_store",
                 temperature_c=15.0)["decision"], "red")

    def test_grafting_blade_needs_supervisor_present(self):
        self.assertEqual(plan("grafting_robot", "graft")["decision"],
                         "red")
        self.assertTrue(plan("grafting_robot", "graft",
                             supervisor_present=True)["ok"])
        self.assertEqual(
            plan("pruning_robot", "prune", supervisor_present=True,
                 people_nearby=True)["decision"], "red")

    def test_tray_variety_mismatch_stops(self):
        self.assertEqual(
            plan("seedling_nursery_robot", "seed_tray",
                 tray_variety_mismatch=True)["decision"], "red")

    def test_child_in_nursery_total_stop(self):
        for family, task in (("seedling_nursery_robot", "transplant"),
                             ("selective_harvest_robot",
                              "selective_harvest"),
                             ("produce_packing_robot", "pack")):
            self.assertEqual(
                plan(family, task, child_in_nursery=True)["decision"],
                "red", family)

    def test_supervisor_confirms_each_workday(self):
        waiting = nursery_horticulture_plan(
            "seedling_nursery_robot", "seed_tray", supervisor="Ana")
        self.assertTrue(waiting["needs_supervisor_confirmation"])
        self.assertEqual(waiting["decision"], "yellow")
        self.assertEqual(
            plan("seedling_nursery_robot", "seed_tray",
                 confirmed_by="Bob")["decision"], "red")
        self.assertEqual(
            nursery_horticulture_plan(
                "seedling_nursery_robot", "seed_tray")["decision"],
            "red")

    def test_estop_and_unknown_and_nan_are_red(self):
        self.assertEqual(
            plan("seedling_nursery_robot", "irrigate",
                 estop=True)["decision"], "red")
        self.assertEqual(plan("warehouse_amr", "seed_tray")["decision"],
                         "red")
        self.assertEqual(
            plan("seedling_nursery_robot", "race")["decision"], "red")
        self.assertEqual(
            plan("grafting_robot", "seed_tray",
                 supervisor_present=True)["decision"], "red")
        self.assertEqual(
            plan("seedling_nursery_robot", "irrigate",
                 humidity_pct=float("nan"))["decision"], "red")
        self.assertEqual(
            plan("monitored_cold_room", "cold_store",
                 telemetry_age_s=60)["decision"], "red")


if __name__ == "__main__":
    unittest.main()
