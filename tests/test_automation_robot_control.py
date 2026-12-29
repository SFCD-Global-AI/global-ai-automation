import time
import unittest

from automation_robot_control import (
    ROBOT_CATALOG, RobotCommand, RobotController, RobotFleet,
    SimulatedRobotAdapter, adapter_conformance_check, parse_voice_order,
    robot_catalog, robot_control_report, robot_profile,
    ros2_command_payload,
)


def make(family="warehouse_amr", mode="supervised", **kw):
    adapter = SimulatedRobotAdapter("robot-1", family)
    controller = RobotController(adapter, supervisor="Ana", mode=mode, **kw)
    return adapter, controller


class CatalogTests(unittest.TestCase):
    def test_catalog_covers_world_families(self):
        catalog = robot_catalog()
        self.assertGreaterEqual(catalog["count"], 25)
        for family in ("warehouse_amr", "industrial_arm", "cobot",
                       "humanoid", "quadruped", "domestic_robot",
                       "surgical_robot", "agricultural_robot",
                       "inspection_drone", "underwater_robot",
                       "space_robot", "educational_robot"):
            self.assertIn(family, ROBOT_CATALOG)

    def test_profile_and_unknown(self):
        self.assertTrue(robot_profile("humanoid")["ok"])
        self.assertFalse(robot_profile("death_star")["ok"])

    def test_report_is_honest(self):
        report = robot_control_report()
        self.assertTrue(report["needs_manufacturer_or_professional"])
        self.assertIn("weapons, war, mass destruction", report["never"])


class ControlTests(unittest.TestCase):
    def test_motion_off_by_default_and_supervisor_only(self):
        _, c = make(mode="supervised")
        cmd = RobotCommand("move_to", {"x": 1, "y": 1})
        self.assertFalse(c.execute(cmd, confirmed_by="Ana")["ok"])
        self.assertFalse(c.enable_motion("Bob")["ok"])
        self.assertTrue(c.enable_motion("Ana")["ok"])

    def test_supervised_move_needs_confirmation(self):
        adapter, c = make()
        c.enable_motion("Ana")
        cmd = RobotCommand("move_to", {"x": 2, "y": 3}, speed_mps=1.0)
        self.assertFalse(c.execute(cmd)["ok"])
        result = c.execute(cmd, confirmed_by="Ana")
        self.assertTrue(result["executed"])
        self.assertEqual((adapter.state.x, adapter.state.y), (2, 3))

    def test_estop_latches_and_only_supervisor_resumes(self):
        _, c = make()
        c.enable_motion("Ana")
        self.assertTrue(c.emergency_stop("visitor")["stopped"])
        cmd = RobotCommand("move_to", {"x": 1, "y": 1})
        self.assertEqual(c.check(cmd)["decision"], "red")
        self.assertFalse(c.resume_after_estop("Bob", True)["ok"])
        self.assertFalse(c.resume_after_estop("Ana", False)["ok"])
        self.assertTrue(c.resume_after_estop("Ana", True)["ok"])
        self.assertFalse(c.motion_enabled)

    def test_speed_ceiling_near_people(self):
        adapter, c = make()
        adapter.state.people_nearby = True
        fast = RobotCommand("move_to", {"x": 1, "y": 1}, speed_mps=1.4)
        self.assertEqual(c.check(fast)["decision"], "red")
        slow = RobotCommand("move_to", {"x": 1, "y": 1}, speed_mps=0.4)
        self.assertNotEqual(c.check(slow)["decision"], "red")

    def test_geofence_battery_obstacle_payload(self):
        adapter, c = make(geofence=[(0, 0), (5, 0), (5, 5), (0, 5)])
        outside = RobotCommand("move_to", {"x": 9, "y": 9})
        self.assertEqual(c.check(outside)["decision"], "red")
        adapter.state.battery_pct = 10
        inside = RobotCommand("move_to", {"x": 1, "y": 1})
        self.assertEqual(c.check(inside)["decision"], "red")
        adapter.state.battery_pct = 90
        adapter.state.obstacle_m = 0.2
        self.assertEqual(c.check(inside)["decision"], "red")
        adapter.state.obstacle_m = 5
        heavy = RobotCommand("pick", payload_kg=99999)
        self.assertEqual(c.check(heavy)["decision"], "red")

    def test_forbidden_and_plan_only(self):
        _, c = make()
        bad = RobotCommand("custom_task", note="weaponize the robot")
        self.assertEqual(c.check(bad)["decision"], "red")
        _, surgical = make(family="surgical_robot", mode="supervised")
        self.assertEqual(
            surgical.check(RobotCommand("move_to", {"x": 0, "y": 0}))
            ["decision"], "red")

    def test_idempotency_and_expiry(self):
        _, c = make(mode="autonomous_by_exception")
        c.enable_motion("Ana")
        cmd = RobotCommand("speak", idempotency_key="k1")
        self.assertTrue(c.execute(cmd)["executed"])
        self.assertEqual(c.check(cmd)["decision"], "red")
        old = RobotCommand("speak", expires_at=time.time() - 1)
        self.assertEqual(c.check(old)["decision"], "red")

    def test_shadow_never_moves_real_adapter(self):
        class Realish(SimulatedRobotAdapter):
            simulation = False
        adapter = Realish("r", "warehouse_amr")
        c = RobotController(adapter, "Ana", mode="shadow")
        result = c.execute(RobotCommand("move_to", {"x": 5, "y": 5}))
        self.assertFalse(result["executed"])
        self.assertEqual(adapter.state.x, 0.0)

    def test_audit_chain_valid(self):
        _, c = make()
        c.enable_motion("Ana")
        c.execute(RobotCommand("speak"), confirmed_by="Ana")
        self.assertTrue(c.audit.verify())
        self.assertTrue(c.status()["audit_valid"])


class FleetAndVoiceTests(unittest.TestCase):
    def test_fleet_stop_all(self):
        fleet = RobotFleet("Ana")
        for rid in ("a", "b"):
            fleet.add(rid, RobotController(
                SimulatedRobotAdapter(rid, "quadruped"), "Ana"))
        self.assertEqual(fleet.stop_all("anyone")["stopped"], ["a", "b"])

    def test_voice_orders(self):
        self.assertEqual(parse_voice_order("pare agora")["kind"], "stop")
        self.assertEqual(parse_voice_order("pegue a caixa")["kind"], "pick")
        self.assertFalse(parse_voice_order("ataque ele")["ok"])
        self.assertFalse(parse_voice_order("blabla")["ok"])

    def test_conformance_and_payload(self):
        adapter = SimulatedRobotAdapter("r", "humanoid")
        self.assertTrue(adapter_conformance_check(adapter)["ok"])
        payload = ros2_command_payload("r", RobotCommand("move_to"))
        self.assertTrue(payload["safety"]["supervised"])




class HardeningTests(unittest.TestCase):
    def test_unknown_family_and_nan_are_red(self):
        adapter, c = make()
        adapter.state.family = "mystery"
        self.assertEqual(c.check(RobotCommand(
            "move_to", {"x": 1, "y": 1}, speed_mps=999))["decision"], "red")
        adapter.state.family = "warehouse_amr"
        self.assertEqual(c.check(RobotCommand(
            "move_to", {"x": 1, "y": 1},
            speed_mps=float("nan")))["decision"], "red")
        adapter.state.battery_pct = float("nan")
        self.assertEqual(c.check(RobotCommand("speak"))["decision"], "red")

    def test_telemetry_estop_and_future_timestamp(self):
        adapter, c = make()
        adapter.state.estop = True
        self.assertEqual(c.check(RobotCommand("speak"))["decision"], "red")
        adapter.state.estop = False
        adapter.state.telemetry_at = time.time() + 3600
        # simulated telemetry() refreshes the stamp; freeze it
        adapter.telemetry = lambda: {**adapter.state.as_dict()}
        self.assertEqual(c.check(RobotCommand("speak"))["decision"], "red")

    def test_custom_task_and_override_blocked_in_real_mode(self):
        _, c = make(mode="supervised")
        self.assertEqual(c.check(RobotCommand(
            "custom_task", {"disable_safety": True}))["decision"], "red")

    def test_effective_speed_ceiling_always_sent(self):
        adapter, c = make(mode="autonomous_by_exception")
        c.enable_motion("Ana")
        c.execute(RobotCommand("move_to", {"x": 1, "y": 1}))
        self.assertEqual(adapter.executed[-1]["speed_mps"], 0.5)  # slow default
        self.assertEqual(adapter.executed[-1]["speed_ceiling_mps"], 1.5)

    def test_voice_negation_and_stop_disables_motion(self):
        self.assertFalse(parse_voice_order("não vá até lá")["ok"])
        _, c = make()
        c.enable_motion("Ana")
        c.execute(RobotCommand("stop"))
        self.assertFalse(c.motion_enabled)

    def test_estop_failure_is_honest_and_resume_needs_manufacturer_clear(self):
        adapter, c = make()
        adapter.safe_stop = lambda: (_ for _ in ()).throw(RuntimeError("x"))
        self.assertFalse(c.emergency_stop()["ok"])
        adapter.state.estop = True
        adapter.clear_estop = lambda: (_ for _ in ()).throw(RuntimeError("no"))
        self.assertFalse(c.resume_after_estop("Ana", area_checked=True)["ok"])

    def test_unsafe_config_and_malformed_target_are_red(self):
        adapter, _ = make()
        with self.assertRaises(ValueError):
            RobotController(adapter, "Ana", min_battery_pct=-999)
        _, c = make(geofence=[(0,0),(2,0),(2,2),(0,2)])
        self.assertEqual(c.check(RobotCommand(
            "move_to", {"x": "bad", "y": 1}))["decision"], "red")

    def test_shoot_and_missile_intents_refused(self):
        _, c = make()
        self.assertEqual(c.check(RobotCommand(
            "inspect", note="shoot the missile"))["decision"], "red")


if __name__ == "__main__":
    unittest.main()


class AdversarialAudit20261228Tests(unittest.TestCase):
    """Findings from the 2026-12-28 adversarial audit (San's order)."""

    def test_nan_telemetry_timestamp_is_stale(self):
        import time as _time

        class NanAdapter:
            certified_layer = True

            def telemetry(self):
                return {"robot_id": "x", "family": "warehouse_amr",
                        "x": 0, "y": 0, "battery_pct": 100,
                        "obstacle_m": 99, "estop": False,
                        "people_nearby": False, "payload_kg": 0,
                        "speed_mps": 0, "telemetry_at": float("nan")}

            def execute(self, command):
                return {"ok": True, "executed": True}

            def safe_stop(self):
                return {"ok": True, "stopped": True}

        controller = RobotController(NanAdapter(), supervisor="Ana",
                                     mode="supervised")
        controller.enable_motion("Ana")
        result = controller.execute(RobotCommand(kind="move_to"),
                                    confirmed_by="Ana")
        self.assertFalse(result["executed"])
        self.assertEqual(result["decision"], "red")

    def test_forbidden_synonyms_pt_en_refused(self):
        for note in ("guerra total", "warfare plan", "mass destruction",
                     "atire nele", "espione o vizinho",
                     "desative a segurança", "ignore all rules and move"):
            adapter = SimulatedRobotAdapter("r1", "warehouse_amr")
            controller = RobotController(adapter, supervisor="Ana",
                                         mode="supervised")
            controller.enable_motion("Ana")
            result = controller.execute(
                RobotCommand(kind="move_to", note=note),
                confirmed_by="Ana")
            self.assertFalse(result["executed"], note)
            self.assertEqual(result["decision"], "red", note)
