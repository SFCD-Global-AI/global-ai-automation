"""ROS 2 / MQTT shadow adapters: plan and observe, never command."""
import pathlib
import unittest

import automation_ros2_mqtt_shadow as shadow

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOOD = {"age_seconds": 1.0, "battery_percent": 80, "person_nearby": False}
SUPERVISOR = "Maria Supervisora"


def ros():
    return shadow.Ros2ShadowAdapter(supervisor_name=SUPERVISOR)


def mqtt():
    return shadow.MqttShadowAdapter(
        broker="mqtts://broker.example:8883", supervisor_name=SUPERVISOR)


class Ros2NameTest(unittest.TestCase):
    def test_valid_names(self):
        for name in ("/robot/cmd_vel", "battery_state", "/a/b/c"):
            self.assertTrue(shadow.validate_ros2_name(name)["valid"], name)

    def test_invalid_names(self):
        for name in ("9bad", "cmd-vel", "/robot//cmd", "robot/", "",
                     None, 42, "/robot/cmd__vel"):
            self.assertFalse(shadow.validate_ros2_name(name)["valid"], name)

    def test_secret_in_name_refused(self):
        result = shadow.validate_ros2_name("/robot/api_token")
        self.assertFalse(result["valid"])
        self.assertEqual(result["level"], "red")


class Ros2AdapterTest(unittest.TestCase):
    def test_domain_id_range(self):
        adapter = shadow.Ros2ShadowAdapter(domain_id=999)
        self.assertFalse(adapter.check_setup()["valid"])
        self.assertTrue(shadow.Ros2ShadowAdapter(domain_id=42)
                        .check_setup()["valid"])

    def test_shadow_mode_must_be_explicit(self):
        adapter = shadow.Ros2ShadowAdapter(shadow_mode=False)
        self.assertEqual(adapter.check_setup()["level"], "red")

    def test_subscribe_telemetry_plan_only(self):
        result = ros().plan_subscribe("battery",
                                      "sensor_msgs/msg/BatteryState")
        self.assertTrue(result["valid"])
        self.assertFalse(result["plan"]["would_send"])
        self.assertFalse(result["connected"])
        self.assertEqual(result["plan"]["target"], "/robot/battery")

    def test_subscribe_command_type_refused(self):
        result = ros().plan_subscribe("cmd_vel",
                                      "geometry_msgs/msg/Twist")
        self.assertFalse(result["valid"])

    def test_qos_validated(self):
        result = ros().plan_subscribe(
            "battery", "sensor_msgs/msg/BatteryState",
            qos={"reliability": "sometimes"})
        self.assertFalse(result["valid"])
        ok = ros().plan_subscribe(
            "battery", "sensor_msgs/msg/BatteryState",
            qos={"reliability": "best_effort", "depth": 5})
        self.assertTrue(ok["valid"])

    def test_stale_or_missing_telemetry_stops(self):
        self.assertEqual(ros().observe_telemetry(None)["level"], "red")
        stale = dict(GOOD, age_seconds=60)
        self.assertEqual(ros().observe_telemetry(stale)["level"], "red")
        bad = dict(GOOD, battery_percent=140)
        self.assertEqual(ros().observe_telemetry(bad)["level"], "red")

    def test_person_nearby_and_unknown_people_sensor(self):
        near = dict(GOOD, person_nearby=True)
        self.assertEqual(ros().observe_telemetry(near)["level"], "red")
        unknown = {"age_seconds": 1.0}
        self.assertEqual(ros().observe_telemetry(unknown)["level"],
                         "yellow")
        ambiguous = dict(GOOD, person_nearby="maybe")
        self.assertEqual(ros().observe_telemetry(ambiguous)["level"],
                         "red")

    def test_twist_within_cap_is_plan_only(self):
        result = ros().plan_publish("cmd_vel", "geometry_msgs/msg/Twist",
                                    {"linear_x": 0.3}, telemetry=GOOD)
        self.assertTrue(result["valid"])
        self.assertEqual(result["level"], "yellow")
        self.assertFalse(result["plan"]["would_send"])
        self.assertFalse(result["moves_robot"])

    def test_twist_over_cap_refused_not_rewritten(self):
        result = ros().plan_publish("cmd_vel", "geometry_msgs/msg/Twist",
                                    {"linear_x": 9.9}, telemetry=GOOD)
        self.assertFalse(result["valid"])
        self.assertNotIn("plan", result)

    def test_command_plan_needs_named_supervisor(self):
        adapter = shadow.Ros2ShadowAdapter()
        result = adapter.plan_publish("cmd_vel",
                                      "geometry_msgs/msg/Twist",
                                      {"linear_x": 0.3}, telemetry=GOOD)
        self.assertFalse(result["valid"])
        self.assertTrue(result["requires_named_human"])

    def test_estop_latches_and_clear_rules(self):
        adapter = ros()
        adapter.press_estop()
        blocked = adapter.plan_publish("cmd_vel",
                                       "geometry_msgs/msg/Twist",
                                       {"linear_x": 0.3}, telemetry=GOOD)
        self.assertFalse(blocked["valid"])
        self.assertFalse(adapter.clear_estop()["valid"])
        self.assertFalse(adapter.clear_estop(SUPERVISOR,
                                             in_person=False)["valid"])
        self.assertTrue(adapter.clear_estop(SUPERVISOR,
                                            in_person=True)["valid"])

    def test_trajectory_joint_cap(self):
        ok = ros().plan_publish(
            "arm/trajectory", "trajectory_msgs/msg/JointTrajectory",
            {"points": [{"positions": [0.1, -0.2]}]}, telemetry=GOOD)
        self.assertTrue(ok["valid"])
        over = ros().plan_publish(
            "arm/trajectory", "trajectory_msgs/msg/JointTrajectory",
            {"points": [{"positions": [9.9]}]}, telemetry=GOOD)
        self.assertFalse(over["valid"])


class MqttAdapterTest(unittest.TestCase):
    def test_wildcards_subscribe_only(self):
        self.assertTrue(mqtt().plan_subscribe("home/+/temperature")
                        ["valid"])
        self.assertFalse(mqtt().plan_publish("home/+/temperature",
                                             {"celsius": 21})["valid"])

    def test_hash_must_be_last_level(self):
        self.assertFalse(shadow.validate_mqtt_topic(
            "home/#/temperature", allow_wildcards=True)["valid"])
        self.assertTrue(shadow.validate_mqtt_topic(
            "home/#", allow_wildcards=True)["valid"])

    def test_broker_label_rules(self):
        bad = shadow.MqttShadowAdapter(broker="mqtt://user:pass@host")
        self.assertFalse(bad.check_setup()["valid"])
        plain = shadow.MqttShadowAdapter(broker="mqtt://broker.example")
        self.assertEqual(plain.check_setup()["level"], "yellow")
        self.assertEqual(mqtt().check_setup()["level"], "green")

    def test_retained_command_refused(self):
        result = mqtt().plan_publish("robot/command", {"move": "forward"},
                                     kind="command", retain=True,
                                     telemetry=GOOD)
        self.assertFalse(result["valid"])

    def test_command_needs_supervisor_and_fresh_telemetry(self):
        anon = shadow.MqttShadowAdapter(
            broker="mqtts://broker.example:8883")
        self.assertFalse(anon.plan_publish(
            "robot/command", {"move": "forward"}, kind="command",
            telemetry=GOOD)["valid"])
        stale = dict(GOOD, age_seconds=60)
        self.assertFalse(mqtt().plan_publish(
            "robot/command", {"move": "forward"}, kind="command",
            telemetry=stale)["valid"])
        ok = mqtt().plan_publish("robot/command", {"move": "forward"},
                                 kind="command", telemetry=GOOD)
        self.assertTrue(ok["valid"])
        self.assertFalse(ok["plan"]["would_send"])

    def test_telemetry_plan_hash_is_deterministic(self):
        first = mqtt().plan_publish("home/kitchen/temperature",
                                    {"celsius": 21})
        second = mqtt().plan_publish("home/kitchen/temperature",
                                     {"celsius": 21})
        self.assertEqual(first["plan"]["plan_hash"],
                         second["plan"]["plan_hash"])
        self.assertFalse(first["sends"])

    def test_secret_payload_refused(self):
        result = mqtt().plan_publish("home/status",
                                     {"password": "hunter2"})
        self.assertFalse(result["valid"])

    def test_qos_and_payload_size_validated(self):
        self.assertFalse(mqtt().plan_publish(
            "home/status", {"ok": True}, qos=7)["valid"])
        self.assertFalse(mqtt().plan_publish(
            "home/status", {"blob": "x" * 20000})["valid"])


class CatalogTest(unittest.TestCase):
    def test_catalog_flags_never_execute(self):
        catalog = shadow.ros2_mqtt_catalog()
        for flag in ("executes", "sends", "moves_robot",
                     "network_opened", "connected"):
            self.assertFalse(catalog[flag], flag)
        self.assertIn("geometry_msgs/msg/Twist",
                      catalog["ros2_command_types_plan_only"])

    def test_conformance_all_ok(self):
        report = shadow.ros2_mqtt_conformance()
        self.assertTrue(report["all_ok"], report["checks"])
        self.assertEqual(shadow.run_all_tests()["passed"],
                         report["total"])

    def test_no_network_or_vendor_imports(self):
        source = (ROOT / "automation_ros2_mqtt_shadow.py").read_text(
            encoding="utf-8")
        for forbidden in ("import socket", "import rclpy", "import paho",
                          "import requests", "urllib.request"):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
