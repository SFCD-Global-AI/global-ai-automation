"""Robot-supervised autonomy: what it does alone and what it never does."""
import time
import unittest
from dataclasses import replace

import automation_autonomy as auto
import automation_robot_control as robot

FENCE = ((0, 0), (20, 0), (20, 20), (0, 20))


def move(x=5, y=5, **kw):
    return robot.RobotCommand("move_to", {"x": x, "y": y}, **kw)


class Real(robot.SimulatedRobotAdapter):
    simulation = False  # behaves like hardware for the gates


def build(family="warehouse_amr", adapter=robot.SimulatedRobotAdapter,
          sensor=None, on_wait=None, **policy):
    rules = auto.AutonomyPolicy(owner="Ana", geofence=FENCE, **policy)
    bot = adapter("r1", family)
    ctl = robot.RobotController(bot, "Ana", mode="autonomous_by_exception")
    runner = auto.AutonomousRunner(
        ctl, auto.RobotSupervisor("sup-1", rules, sensor), on_wait)
    runner.start()
    return bot, runner


class Levels(unittest.TestCase):
    def test_levels_come_from_catalog_flags(self):
        for family, level in (("warehouse_amr", "alone"),
                              ("welding_robot", "isolated_area"),
                              ("hospital_robot", "signature"),
                              ("surgical_robot", "plan_only")):
            self.assertEqual(auto.autonomy_level(family)["level"], level)
        chart = auto.autonomy_map()
        self.assertEqual(sum(chart["counts"].values()),
                         len(robot.ROBOT_CATALOG))


class WorksAlone(unittest.TestCase):
    def test_no_person_needed_for_safe_work(self):
        _, runner = build()
        report = runner.run([move(1, 1), move(2, 2), move(3, 3)])
        self.assertEqual(report["autonomy_pct"], 100.0)
        self.assertEqual(report["needs_person"], [])

    def test_waits_for_people_and_recharges_by_itself(self):
        def on_wait(reason):
            bot.state.people_nearby = False

        bot, runner = build(on_wait=on_wait)
        bot.state.people_nearby = True
        bot.state.battery_pct = 5.0
        report = runner.run([move()])
        self.assertEqual(len(report["done"]), 1)
        self.assertIn("charge", [c["kind"] for c in bot.executed])

    def test_fleet_takes_over_and_estop_stays(self):
        result = auto.simulate_shift()
        self.assertEqual((result["done"], result["needs_person"]), (6, 0))
        self.assertGreater(result["handovers"], 0)
        self.assertTrue(result["estop_still_latched"])


class SupervisorCannotWiden(unittest.TestCase):
    def test_approval_is_exact_and_single_use(self):
        bot, runner = build()
        ctl, sup = runner.controller, runner.supervisor
        approval = sup.approve(move(1, 1))
        self.assertFalse(ctl.execute_delegated(move(9, 9), approval)["ok"])
        approval = sup.approve(move(1, 1))
        self.assertTrue(ctl.execute_delegated(move(1, 1), approval)["ok"])
        self.assertFalse(ctl.execute_delegated(move(1, 1), approval)["ok"])
        self.assertEqual(len(bot.executed), 1)

    def test_only_the_delegated_robot_and_only_by_the_owner(self):
        _, runner = build()
        ctl = runner.controller
        other = auto.RobotSupervisor("intruder", runner.supervisor.policy)
        self.assertFalse(ctl.execute_delegated(
            move(), other.approve(move()))["ok"])
        self.assertFalse(ctl.delegate_to("intruder", by="sup-1")["ok"])
        strict = robot.RobotController(
            robot.SimulatedRobotAdapter("r2", "warehouse_amr"), "Ana",
            mode="supervised")
        self.assertFalse(strict.delegate_to("sup-1", by="Ana")["ok"])

    def test_red_never_runs(self):
        bot, runner = build()
        outside = move(99, 99)
        result = runner.controller.execute_delegated(
            outside, runner.supervisor.approve(outside))
        self.assertFalse(result["executed"])
        self.assertEqual(len(runner.run([outside])["refused"]), 1)
        self.assertEqual(bot.executed, [])

    def test_policy_limits_kinds_and_speed(self):
        bot, runner = build(max_speed_mps=0.4)
        report = runner.run([robot.RobotCommand("open_door"),
                             move(speed_mps=1.5)])
        self.assertEqual(len(report["refused"]), 1)
        self.assertEqual(bot.executed[-1]["speed_mps"], 0.4)


class DoubtMeansSafe(unittest.TestCase):
    def test_hazard_alerts_and_does_not_move(self):
        bot, runner = build(sensor=lambda: {
            "people_nearby": False, "obstacle_m": 9, "hazards": ["fire"]})
        report = runner.run([move()])
        self.assertIn(("fire", "193"), report["alerts"])
        self.assertNotIn("move_to", [c["kind"] for c in bot.executed])

    def test_stop_in_the_queue_is_always_obeyed(self):
        bot, runner = build()
        bot.state.people_nearby = True
        report = runner.run([robot.RobotCommand("stop")])
        self.assertEqual(len(report["done"]), 1)
        self.assertTrue(bot.state.estop)

    def test_blind_supervisor_holds_the_robot(self):
        def broken():
            raise ConnectionError("camera lost")

        bot, runner = build(sensor=broken)
        self.assertEqual(len(runner.run([move()])["waiting"]), 1)
        self.assertEqual(bot.executed, [])

    def test_second_sensor_wins_when_it_sees_people(self):
        bot, runner = build("inventory_scanning_robot", sensor=lambda: {
            "people_nearby": True, "obstacle_m": 9})
        runner.run([move(speed_mps=1.0)])
        self.assertEqual(bot.executed[-1]["speed_mps"], 0.3)

    def test_unknown_outcome_is_not_retried_or_handed_over(self):
        class Lost(robot.SimulatedRobotAdapter):
            def execute(self, command):
                raise TimeoutError("no answer")

        _, runner = build(adapter=Lost)
        report = runner.run([move(1, 1), move(2, 2)])
        self.assertEqual(len(report["needs_person"]), 1)
        self.assertEqual(len(report["blocked"]), 1)


class RealRobotGates(unittest.TestCase):
    clear = staticmethod(lambda: {"people_nearby": False, "obstacle_m": 9})

    def test_needs_own_sensor(self):
        with self.assertRaises(ValueError):
            build(adapter=Real)

    def test_signature_is_per_shift_and_expires(self):
        for ends, done in ((0.0, 0), (time.time() - 1, 0),
                           (float("inf"), 0), (time.time() + 3600, 1)):
            _, runner = build("hospital_robot", Real, self.clear,
                              professional="Dra. Lia", shift_ends_at=ends)
            report = runner.run([move()])
            self.assertEqual(len(report["done"]), done)
            self.assertEqual(len(report["needs_person"]), 1 - done)

    def test_isolated_area_stops_when_someone_enters(self):
        _, runner = build("welding_robot", Real, self.clear)
        self.assertEqual(len(runner.run([move()])["needs_person"]), 1)
        bot, runner = build("welding_robot", Real, self.clear,
                            isolated_area=True)
        self.assertEqual(len(runner.run([move()])["done"]), 1)
        bot.state.people_nearby = True
        self.assertEqual(len(runner.run([move(1, 1)])["waiting"]), 1)

    def test_plan_only_never_acts(self):
        bot, runner = build("surgical_robot", Real, self.clear,
                            professional="Dr. Caio",
                            shift_ends_at=time.time() + 3600, consent=True)
        report = runner.run([move()])
        self.assertEqual(len(report["needs_person"]), 1)
        self.assertEqual(bot.executed, [])


if __name__ == "__main__":
    unittest.main()
