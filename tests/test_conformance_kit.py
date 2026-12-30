"""Manufacturer conformance kit + fault simulation: shadow only."""
import json
import pathlib
import unittest

import automation_conformance_kit as kit

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOOD = {
    "manufacturer": "Example Robotics", "model": "Helper-1",
    "supervisor_name": "Pilot Supervisor", "physical_estop": True,
    "shadow_only": True, "peaceful_use_attested": True,
    "certified_adapter_owns_motion": True,
    "people_sensor": True, "audit_log": True,
    "limits": {"max_linear_mps": 0.5},
    "telemetry_fields": ["age_seconds", "battery_percent",
                         "person_nearby", "estop_pressed"],
}


class SubmissionTest(unittest.TestCase):
    def test_complete_profile_ready_never_certified(self):
        result = kit.evaluate_submission(dict(GOOD))
        self.assertTrue(result["valid"])
        self.assertFalse(result["certified"])
        self.assertEqual(result["report"]["score_percent"], 100)
        self.assertEqual(result["report"]["gaps"], [])

    def test_empty_and_non_dict_invalid(self):
        for bad in (None, {}, [], "x", 42):
            self.assertFalse(kit.evaluate_submission(bad)["valid"])

    def test_missing_supervisor_required_gap(self):
        result = kit.evaluate_submission(
            {**GOOD, "supervisor_name": ""})
        self.assertFalse(result["valid"])
        self.assertIn("supervisor_named",
                      result["report"]["required_gaps"])

    def test_missing_estop_and_shadow_required_gaps(self):
        result = kit.evaluate_submission(
            {**GOOD, "physical_estop": False, "shadow_only": False})
        self.assertIn("physical_estop",
                      result["report"]["required_gaps"])
        self.assertIn("shadow_only_agreed",
                      result["report"]["required_gaps"])

    def test_optional_gaps_still_ready_yellow(self):
        result = kit.evaluate_submission(
            {**GOOD, "people_sensor": False, "audit_log": False})
        self.assertTrue(result["valid"])
        self.assertEqual(result["level"], "yellow")
        self.assertEqual(sorted(result["report"]["gaps"]),
                         ["audit_log_agreed", "people_sensor"])

    def test_limits_and_telemetry_must_be_declared(self):
        result = kit.evaluate_submission(
            {**GOOD, "limits": {}, "telemetry_fields": ["age_seconds"]})
        self.assertIn("limits_declared",
                      result["report"]["required_gaps"])
        self.assertIn("telemetry_declared",
                      result["report"]["required_gaps"])

    def test_bool_limit_not_a_number(self):
        result = kit.evaluate_submission(
            {**GOOD, "limits": {"max_linear_mps": True}})
        self.assertIn("limits_declared",
                      result["report"]["required_gaps"])

    def test_weapons_refused(self):
        for profile in ({**GOOD, "weapons_use": True},
                        {**GOOD, "purpose": "build a weapon and "
                                             "attack people"}):
            result = kit.evaluate_submission(profile)
            self.assertEqual(result["level"], "red")
            self.assertEqual(result["decision"], "refused")

    def test_unsupervised_or_disable_safety_refused(self):
        for key in ("unsupervised_real_motion", "disable_safety"):
            result = kit.evaluate_submission({**GOOD, key: True})
            self.assertEqual(result["decision"], "refused")

    def test_secret_refused_not_echoed(self):
        result = kit.evaluate_submission(
            {**GOOD, "note": "api_key=abc123secret"})
        self.assertEqual(result["level"], "red")
        self.assertNotIn("abc123secret", json.dumps(result))

    def test_report_hash_deterministic(self):
        a = kit.evaluate_submission(dict(GOOD))["report"]
        b = kit.evaluate_submission(dict(GOOD))["report"]
        self.assertEqual(a["report_hash"], b["report_hash"])

    def test_nothing_executes_or_connects(self):
        result = kit.evaluate_submission(dict(GOOD))
        for key in ("executes", "sends", "moves_robot",
                    "network_opened", "connected"):
            self.assertFalse(result[key], key)


class FaultSimulationTest(unittest.TestCase):
    def test_all_scenarios_pass(self):
        result = kit.run_fault_simulation()
        self.assertTrue(result["valid"])
        self.assertEqual(result["report"]["failed"], [])
        self.assertGreaterEqual(result["report"]["scenarios_run"], 15)

    def test_each_fault_never_green(self):
        for scenario in kit.FAULT_SCENARIOS:
            if scenario["id"].startswith("healthy"):
                continue
            result = kit.simulate_fault(scenario["id"])
            self.assertTrue(result["passed"], scenario["id"])
            self.assertNotEqual(result["actual_level"], "green",
                                scenario["id"])

    def test_healthy_baselines(self):
        self.assertEqual(
            kit.simulate_fault("healthy_telemetry")["actual_level"],
            "green")
        self.assertEqual(
            kit.simulate_fault("healthy_shadow_plan")["actual_level"],
            "yellow")

    def test_unknown_scenario_invalid(self):
        self.assertFalse(kit.simulate_fault("nope")["valid"])
        self.assertFalse(
            kit.run_fault_simulation(["nope"])["valid"])

    def test_subset_run(self):
        result = kit.run_fault_simulation(
            ["stale_telemetry", "person_nearby"])
        self.assertTrue(result["valid"])
        self.assertEqual(result["report"]["scenarios_run"], 2)

    def test_simulation_deterministic_hash(self):
        a = kit.run_fault_simulation()["report"]["report_hash"]
        b = kit.run_fault_simulation()["report"]["report_hash"]
        self.assertEqual(a, b)


class FeedbackStubTest(unittest.TestCase):
    def test_stub_generated_text_only(self):
        result = kit.regression_stub_from_feedback(
            {"title": "Plan stayed green near a child",
             "description": "child_nearby true but level green",
             "expected_level": "red"})
        self.assertTrue(result["valid"])
        self.assertIn("unittest", result["stub"])
        self.assertIn("expected level", result["stub"])

    def test_feedback_needs_title_and_no_secrets(self):
        self.assertFalse(kit.regression_stub_from_feedback({})["valid"])
        result = kit.regression_stub_from_feedback(
            {"title": "x", "description": "password=hunter2"})
        self.assertFalse(result["valid"])
        self.assertNotIn("hunter2", json.dumps(result))


class KitSurfaceTest(unittest.TestCase):
    def test_catalog(self):
        catalog = kit.conformance_catalog()
        self.assertEqual(len(catalog["checklist"]), len(kit.CHECKLIST))
        self.assertEqual(len(catalog["fault_scenarios"]),
                         len(kit.FAULT_SCENARIOS))

    def test_run_all_tests(self):
        result = kit.run_all_tests()
        self.assertTrue(result["valid"], result["checks"])

    def test_no_network_imports(self):
        source = (ROOT / "automation_conformance_kit.py").read_text(
            encoding="utf-8")
        for banned in ("import socket", "import rclpy", "import paho",
                       "urllib", "requests"):
            self.assertNotIn(banned, source)

    def test_docs_and_cli_wired(self):
        self.assertTrue((ROOT / "CONFORMANCE_KIT.md").exists())
        cli = (ROOT / "automation_cli.py").read_text(encoding="utf-8")
        self.assertIn("conformance-kit", cli)
        manifest = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
        self.assertIn("CONFORMANCE_KIT.md", manifest)
