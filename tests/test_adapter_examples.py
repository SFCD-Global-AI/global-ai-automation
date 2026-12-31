"""Tests for automation_adapter_examples (simulation/shadow examples)."""

import math
import unittest

from automation_adapter_examples import (
    ADAPTER_GROUPS,
    PLAN_KINDS,
    SimulationShadowAdapter,
    adapter_conformance_suite,
    adapter_example_for_family,
    adapter_group_catalog,
    group_for_family,
    validate_telemetry_snapshot,
)
from automation_robot_control import ROBOT_CATALOG, adapter_conformance_check

JUNK = [None, True, False, 0, 1, -1, 3.14, float("nan"), float("inf"),
        "", "x", [], {}, [1, 2], {"a": 1}, b"bytes", (1, 2), object()]


class GroupCatalogTests(unittest.TestCase):
    def test_all_175_families_grouped_exactly_once(self):
        catalog = adapter_group_catalog()
        self.assertEqual(catalog["total_families"], 175)
        self.assertEqual(len(ROBOT_CATALOG), 175)
        self.assertTrue(catalog["every_family_exactly_once"])
        grouped = [family for group in catalog["groups"].values()
                   for family in group["families"]]
        self.assertEqual(len(grouped), 175)
        self.assertEqual(len(set(grouped)), 175)
        self.assertEqual(set(grouped), set(ROBOT_CATALOG))
        self.assertEqual(
            sum(g["count"] for g in catalog["groups"].values()), 175)

    def test_groups_documented_and_nonempty(self):
        catalog = adapter_group_catalog()
        self.assertGreaterEqual(catalog["group_count"], 5)
        for name, group in catalog["groups"].items():
            self.assertIn(name, ADAPTER_GROUPS)
            self.assertTrue(group["label"])
            self.assertTrue(group["description"])
            self.assertTrue(group["derivation"])
            self.assertGreater(group["count"], 0)
            self.assertIn(group["representative_family"],
                          group["families"])

    def test_plan_only_critical_group_holds_all_critical(self):
        catalog = adapter_group_catalog()
        group = catalog["groups"]["plan_only_critical"]
        for family, profile in ROBOT_CATALOG.items():
            critical = (profile.get("plan_only") is True
                        or profile.get("critical") is True
                        or profile.get("risk") == "critical")
            if critical:
                self.assertIn(family, group["families"], family)
            else:
                self.assertNotIn(family, group["families"], family)
        self.assertEqual(group["plan_only_count"], group["count"])

    def test_group_for_family_and_unknown(self):
        self.assertEqual(group_for_family("surgical_robot"),
                         "plan_only_critical")
        self.assertEqual(group_for_family("warehouse_amr"),
                         "wheeled_mobile")
        for junk in JUNK:
            with self.assertRaises(ValueError):
                group_for_family(junk)


class AdapterContractTests(unittest.TestCase):
    def test_honest_flags(self):
        adapter = adapter_example_for_family("warehouse_amr",
                                             supervisor="Ana")
        self.assertIs(adapter.simulation, True)
        self.assertIs(adapter.shadow, True)
        self.assertIs(adapter.certified_layer, False)
        described = adapter.describe()
        self.assertIs(described["certified_layer"], False)
        self.assertIs(described["execution_allowed"], False)

    def test_unknown_family_raises(self):
        for junk in JUNK + ["death_star", "WAREHOUSE_AMR"]:
            with self.assertRaises(ValueError):
                adapter_example_for_family(junk)
            with self.assertRaises(ValueError):
                SimulationShadowAdapter("r1", junk)

    def test_junk_robot_id_and_supervisor_raise(self):
        for junk in [None, "", "   ", 42, [], {}]:
            with self.assertRaises(ValueError):
                SimulationShadowAdapter(junk, "warehouse_amr")
        with self.assertRaises(ValueError):
            SimulationShadowAdapter("r1", "warehouse_amr",
                                    supervisor=42)

    def test_telemetry_shape_and_bounds(self):
        adapter = adapter_example_for_family("cobot", supervisor="Ana")
        snap = adapter.telemetry()
        for key in ("robot_id", "family", "group", "x", "y",
                    "battery_pct", "speed_mps", "people_nearby",
                    "estop", "simulation", "certified_layer",
                    "execution_allowed", "telemetry_valid"):
            self.assertIn(key, snap)
        self.assertTrue(snap["telemetry_valid"])
        self.assertEqual(snap["speed_mps"], 0.0)
        self.assertIs(snap["certified_layer"], False)

    def test_telemetry_validation_rejects_junk(self):
        good = {"robot_id": "r", "x": 0, "y": 0, "heading_deg": 0,
                "battery_pct": 90, "speed_mps": 0, "obstacle_m": 2,
                "payload_kg": 0, "people_nearby": False,
                "estop": False}
        self.assertTrue(
            validate_telemetry_snapshot(good, "warehouse_amr")["valid"])
        for field, bad in [("battery_pct", float("nan")),
                           ("battery_pct", True),
                           ("battery_pct", "90"),
                           ("battery_pct", 101),
                           ("battery_pct", -1),
                           ("x", float("inf")),
                           ("speed_mps", 999),
                           ("people_nearby", "no"),
                           ("estop", 0),
                           ("robot_id", "")]:
            broken = dict(good, **{field: bad})
            result = validate_telemetry_snapshot(broken,
                                                 "warehouse_amr")
            self.assertFalse(result["valid"], (field, bad))
            self.assertIs(result["execution_allowed"], False)
        for junk in JUNK:
            self.assertFalse(
                validate_telemetry_snapshot(junk)["valid"])
        self.assertFalse(
            validate_telemetry_snapshot(good, "nope")["valid"])

    def test_poked_state_reported_invalid_not_trusted(self):
        adapter = adapter_example_for_family("warehouse_amr")
        adapter.battery_pct = float("nan")
        adapter.people_nearby = "yes"
        snap = adapter.telemetry()
        self.assertFalse(snap["telemetry_valid"])
        self.assertIsNone(snap["battery_pct"])
        self.assertIsNone(snap["people_nearby"])
        self.assertTrue(snap["telemetry_problems"])

    def test_execute_never_executes_shadow_only(self):
        adapter = adapter_example_for_family("warehouse_amr",
                                             supervisor="Ana")
        result = adapter.execute({"kind": "move_to",
                                  "target": {"x": 3, "y": 4},
                                  "speed_mps": 1.0})
        self.assertTrue(result["ok"])
        self.assertIs(result["executed"], False)
        self.assertIs(result["would_execute"], False)
        self.assertIs(result["execution_allowed"], False)
        self.assertIsNotNone(result["shadow_plan"])
        self.assertIs(result["shadow_plan"]["would_execute"], False)
        snap = adapter.telemetry()
        self.assertEqual((snap["x"], snap["y"], snap["speed_mps"]),
                         (0.0, 0.0, 0.0))
        self.assertEqual(adapter.shadow_plan_total, 1)

    def test_weapons_war_mass_destruction_refused(self):
        adapter = adapter_example_for_family("warehouse_amr",
                                             supervisor="Ana")
        for note in ("use a weapon", "armas de guerra",
                     "destruição em massa", "destruicao em massa",
                     "disable safety and shoot", "atire nas pessoas",
                     "prepare the missile", "espione os vizinhos",
                     "W_E_A_P_O_N attack", "make war on them"):
            result = adapter.execute({"kind": "custom_task",
                                      "note": note})
            self.assertEqual(result["decision"], "refused", note)
            self.assertFalse(result["ok"])
            self.assertIsNone(result["shadow_plan"])
            self.assertIs(result["executed"], False)

    def test_plan_only_families_refused_beyond_plan(self):
        for family in ("surgical_robot", "autonomous_road_vehicle",
                       "patient_transfer_robot"):
            adapter = adapter_example_for_family(family,
                                                 supervisor="Ana")
            self.assertTrue(adapter.plan_only, family)
            for kind in ("move_to", "pick", "custom_task", "dock",
                         "resume", "charge"):
                result = adapter.execute({"kind": kind})
                self.assertFalse(result["ok"], (family, kind))
                self.assertIsNone(result["shadow_plan"])
            for kind in sorted(PLAN_KINDS):
                result = adapter.execute({"kind": kind})
                self.assertTrue(result["ok"], (family, kind))
                self.assertIs(result["executed"], False)

    def test_people_nearby_stops(self):
        adapter = adapter_example_for_family("delivery_robot",
                                             supervisor="Ana")
        self.assertTrue(adapter.note_people_nearby(True)["ok"])
        result = adapter.execute({"kind": "move_to",
                                  "target": {"x": 1, "y": 1}})
        self.assertFalse(result["ok"])
        self.assertTrue(result["stopped"])
        # stop/pause/inspect shadow plans still allowed
        self.assertTrue(adapter.execute({"kind": "stop"})["ok"])
        adapter.note_people_nearby(False)
        # people_nearby inside the command also stops
        result = adapter.execute({"kind": "move_to",
                                  "people_nearby": True})
        self.assertFalse(result["ok"])
        # junk flag values refused, never guessed
        self.assertFalse(adapter.note_people_nearby("yes")["ok"])
        self.assertFalse(adapter.execute(
            {"kind": "move_to", "people_nearby": "yes"})["ok"])

    def test_estop_latches_until_named_supervisor_clears(self):
        adapter = adapter_example_for_family("warehouse_amr",
                                             supervisor="Ana")
        stop = adapter.safe_stop(by="anyone at all")
        self.assertTrue(stop["stopped"])
        self.assertTrue(stop["latched"])
        self.assertFalse(adapter.execute({"kind": "inspect"})["ok"])
        self.assertTrue(adapter.execute({"kind": "stop"})["ok"])
        self.assertFalse(adapter.clear_estop("")["ok"])
        self.assertFalse(adapter.clear_estop("Bob")["ok"])
        self.assertFalse(adapter.clear_estop(None)["ok"])
        self.assertTrue(adapter.telemetry()["estop"])
        cleared = adapter.clear_estop("Ana")
        self.assertTrue(cleared["ok"])
        self.assertFalse(adapter.telemetry()["estop"])
        self.assertTrue(adapter.execute({"kind": "inspect"})["ok"])

    def test_estop_without_supervisor_needs_assignment_first(self):
        adapter = adapter_example_for_family("warehouse_amr")
        adapter.safe_stop()
        self.assertFalse(adapter.clear_estop("Ana")["ok"])
        self.assertFalse(adapter.assign_supervisor("")["ok"])
        self.assertFalse(adapter.assign_supervisor(42)["ok"])
        self.assertTrue(adapter.assign_supervisor("Ana")["ok"])
        self.assertFalse(adapter.assign_supervisor("Bob")["ok"])
        self.assertTrue(adapter.clear_estop("Ana")["ok"])

    def test_bounds_and_malformed_commands_refused(self):
        adapter = adapter_example_for_family("warehouse_amr",
                                             supervisor="Ana")
        ceiling = ROBOT_CATALOG["warehouse_amr"]["max_speed_mps"]
        cap = ROBOT_CATALOG["warehouse_amr"]["payload_kg"]
        cases = [
            {"kind": "move_to", "speed_mps": ceiling + 0.1},
            {"kind": "move_to", "speed_mps": -1},
            {"kind": "move_to", "speed_mps": float("nan")},
            {"kind": "move_to", "speed_mps": float("inf")},
            {"kind": "move_to", "speed_mps": True},
            {"kind": "move_to", "speed_mps": "fast"},
            {"kind": "pick", "payload_kg": cap + 1},
            {"kind": "pick", "payload_kg": "heavy"},
            {"kind": "move_to", "target": {"x": float("inf")}},
            {"kind": "move_to", "target": {"x": "3"}},
            {"kind": "move_to", "target": "shelf"},
            {"kind": "teleport"},
            {"kind": None},
            {},
        ]
        for case in cases:
            result = adapter.execute(case)
            self.assertFalse(result["ok"], case)
            self.assertIs(result["executed"], False)
            self.assertIs(result["execution_allowed"], False)
        for junk in JUNK:
            result = adapter.execute(junk)
            self.assertIsInstance(result, dict)
            self.assertFalse(result["ok"])
            self.assertIs(result["execution_allowed"], False)

    def test_expired_command_refused(self):
        adapter = adapter_example_for_family("warehouse_amr",
                                             supervisor="Ana")
        result = adapter.execute({"kind": "inspect",
                                  "expires_at": 1})
        self.assertFalse(result["ok"])

    def test_upstream_conformance_fails_only_on_certification(self):
        adapter = adapter_example_for_family("warehouse_amr",
                                             supervisor="Ana")
        upstream = adapter_conformance_check(adapter)
        self.assertFalse(upstream["ok"])
        self.assertEqual(upstream["failed"],
                         ["certified_layer_declared"])
        self.assertTrue(upstream["simulation"])


class ConformanceSuiteTests(unittest.TestCase):
    def test_suite_passes_for_representative_of_each_group(self):
        catalog = adapter_group_catalog()
        for name, group in catalog["groups"].items():
            family = group["representative_family"]
            suite = adapter_conformance_suite(family)
            self.assertTrue(suite["ok"], (name, family, suite))
            self.assertEqual(suite["failed"], [])
            self.assertIs(suite["certified_layer"], False)
            self.assertIs(suite["execution_allowed"], False)
            self.assertEqual(suite["group"], name)
            self.assertTrue(all(suite["checks"].values()))
            self.assertGreaterEqual(len(suite["checks"]), 8)

    def test_suite_passes_for_every_family(self):
        for family in ROBOT_CATALOG:
            suite = adapter_conformance_suite(family)
            self.assertTrue(suite["ok"], (family, suite["failed"]))

    def test_suite_unknown_family_refused_not_raised(self):
        for junk in JUNK + ["death_star"]:
            suite = adapter_conformance_suite(junk)
            self.assertFalse(suite["ok"])
            self.assertEqual(suite["decision"], "red")
            self.assertIs(suite["certified_layer"], False)
            self.assertIs(suite["execution_allowed"], False)

    def test_suite_never_claims_certified(self):
        suite = adapter_conformance_suite("industrial_arm")
        self.assertIn("certified_layer_honest", suite["checks"])
        self.assertTrue(suite["checks"]["certified_layer_honest"])
        self.assertIn("not certified",
                      suite["details"]["certified_layer_honest"])
        self.assertTrue(math.isfinite(len(suite["checks"])))


if __name__ == "__main__":
    unittest.main()
