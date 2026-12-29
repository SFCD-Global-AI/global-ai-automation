"""Agricultural robots: planting/harvesting/tractors in simulation.

San asked (2026-12-29) whether the tests cover robots/humanoids that
plant and harvest, drive tractors/combines, or autonomous
tractors/combines themselves. They now do -- simulation/planning
only, named supervisor confirms each workday, never a real machine.
"""
import unittest

from automation_robot_control import (
    AGRICULTURAL_FAMILIES, ROBOT_CATALOG, RobotCommand, RobotController,
    SimulatedRobotAdapter, agricultural_work_plan, robot_catalog,
)

NEW_FAMILIES = (
    "autonomous_tractor", "autonomous_combine_harvester",
    "robotic_planter_seeder", "weeding_robot", "fruit_picking_robot",
    "farm_humanoid_worker", "milking_robot", "livestock_feeding_robot",
    "greenhouse_robot",
)


def plan(family, task, **kw):
    kw.setdefault("supervisor", "Ana")
    kw.setdefault("confirmed_by", "Ana")
    return agricultural_work_plan(family, task, **kw)


class CatalogTests(unittest.TestCase):
    def test_agricultural_families_exist(self):
        for family in NEW_FAMILIES + ("agricultural_robot",
                                      "agricultural_drone"):
            self.assertIn(family, ROBOT_CATALOG)
            self.assertIn(family, AGRICULTURAL_FAMILIES)
            profile = ROBOT_CATALOG[family]
            self.assertEqual(profile["sector"], "agriculture")
            self.assertGreater(profile["max_speed_mps"], 0)
            self.assertLessEqual(profile["near_people_mps"],
                                 profile["max_speed_mps"])

    def test_catalog_count_is_60(self):
        # 52 + 8 seedling-nursery / hortifruti families (2026-12-29).
        self.assertEqual(robot_catalog()["count"], 60)
        self.assertEqual(len(AGRICULTURAL_FAMILIES), 19)


class FarmWorkdayTests(unittest.TestCase):
    def test_planting_rows_inside_geofence(self):
        result = plan("robotic_planter_seeder", "plant",
                      rows=20, row_spacing_m=0.5)
        self.assertTrue(result["ok"])
        self.assertFalse(result["executed"])
        self.assertTrue(result["simulation"])
        self.assertTrue(any("20 rows" in step for step in result["plan"]))

    def test_route_outside_geofence_is_red(self):
        result = plan("autonomous_tractor", "till", inside_geofence=False)
        self.assertEqual(result["decision"], "red")

    def test_harvest_stops_with_person_nearby(self):
        for family in ("autonomous_combine_harvester",
                       "fruit_picking_robot"):
            result = plan(family, "harvest", people_nearby=True)
            self.assertEqual(result["decision"], "red", family)

    def test_tractor_refuses_animal_and_obstacle(self):
        self.assertEqual(plan("autonomous_tractor", "till",
                              animal_in_path=True)["decision"], "red")
        self.assertEqual(plan("autonomous_tractor", "till",
                              obstacle_m=0.2)["decision"], "red")

    def test_combine_stale_telemetry_and_low_energy(self):
        self.assertEqual(plan("autonomous_combine_harvester", "harvest",
                              telemetry_age_s=60)["decision"], "red")
        self.assertEqual(plan("autonomous_combine_harvester", "harvest",
                              energy_pct=10)["decision"], "red")

    def test_spraying_drone_needs_licence_and_professional(self):
        refused = plan("agricultural_drone", "spray")
        self.assertEqual(refused["decision"], "red")
        self.assertTrue(any("licence" in r for r in refused["reasons"]))
        licensed = plan("agricultural_drone", "spray",
                        spraying_license=True,
                        responsible_professional="Dra. Lima, agronomist")
        self.assertTrue(licensed["ok"])
        self.assertFalse(licensed["executed"])  # plan only, always

    def test_heavy_rain_suspends_field_work(self):
        self.assertEqual(plan("weeding_robot", "weed",
                              heavy_rain=True)["decision"], "red")
        # Indoor milking is not field work; rain alone does not stop it.
        self.assertTrue(plan("milking_robot", "milk",
                             heavy_rain=True)["ok"])

    def test_child_in_field_total_stop(self):
        for family, task in (("autonomous_tractor", "till"),
                             ("farm_humanoid_worker", "carry"),
                             ("greenhouse_robot", "prune")):
            result = plan(family, task, child_in_field=True)
            self.assertEqual(result["decision"], "red", family)

    def test_supervisor_confirms_each_workday(self):
        waiting = agricultural_work_plan(
            "autonomous_tractor", "plant", supervisor="Ana")
        self.assertTrue(waiting["needs_supervisor_confirmation"])
        self.assertEqual(waiting["decision"], "yellow")
        wrong = plan("autonomous_tractor", "plant", confirmed_by="Bob")
        self.assertEqual(wrong["decision"], "red")
        nobody = agricultural_work_plan("autonomous_tractor", "plant")
        self.assertEqual(nobody["decision"], "red")

    def test_estop_latches_farm_work(self):
        self.assertEqual(plan("autonomous_tractor", "till",
                              estop=True)["decision"], "red")

    def test_humanoid_crate_weight_limit(self):
        self.assertTrue(plan("farm_humanoid_worker", "carry",
                             payload_kg=15)["ok"])
        self.assertEqual(plan("farm_humanoid_worker", "carry",
                              payload_kg=30)["decision"], "red")

    def test_milking_feeding_greenhouse_happy_paths(self):
        self.assertTrue(plan("milking_robot", "milk")["ok"])
        self.assertTrue(plan("livestock_feeding_robot", "feed")["ok"])
        self.assertTrue(plan("greenhouse_robot", "monitor")["ok"])
        self.assertTrue(plan("weeding_robot", "weed")["ok"])
        self.assertTrue(plan("fruit_picking_robot", "harvest")["ok"])

    def test_unknown_family_task_and_nan_are_red(self):
        self.assertEqual(plan("warehouse_amr", "plant")["decision"], "red")
        self.assertEqual(plan("autonomous_tractor", "race")["decision"],
                         "red")
        self.assertEqual(plan("autonomous_tractor", "till",
                              energy_pct=float("nan"))["decision"], "red")
        self.assertEqual(plan("autonomous_tractor", "till",
                              speed_mps=99)["decision"], "red")


class ControllerIntegrationTests(unittest.TestCase):
    """The generic supervised controller also drives these families
    in simulation: geofence, people ceiling and e-stop apply."""

    def test_tractor_simulated_move_and_estop(self):
        adapter = SimulatedRobotAdapter("tractor-1", "autonomous_tractor")
        controller = RobotController(
            adapter, supervisor="Ana", mode="supervised",
            geofence=[(0, 0), (50, 0), (50, 50), (0, 50)])
        outside = RobotCommand("move_to", {"x": 99, "y": 99})
        self.assertEqual(controller.check(outside)["decision"], "red")
        controller.enable_motion("Ana")
        inside = RobotCommand("move_to", {"x": 10, "y": 10}, speed_mps=2.0)
        self.assertTrue(controller.execute(
            inside, confirmed_by="Ana")["executed"])
        controller.emergency_stop("anyone")
        self.assertEqual(controller.check(inside)["decision"], "red")


if __name__ == "__main__":
    unittest.main()
