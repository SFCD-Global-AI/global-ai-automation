"""Increment 33: two separate rescue robot systems.

Beach lifesaving robots are BEACH ONLY; fire/collapse/flood etc.
are firefighter robots. Plan/simulation/shadow only.
"""
import unittest

import automation_lifesaving_robots as rescue


class TestSeparation(unittest.TestCase):
    def test_beach_scenarios_are_beach_only(self):
        cat = rescue.beach_lifesaving_catalog()
        self.assertEqual(cat["system"], "beach_lifesaving")
        self.assertTrue(all(s["scenario"].startswith("beach_")
                            for s in cat["scenarios"]))
        names = {s["scenario"] for s in cat["scenarios"]}
        for forbidden in ("building_fire", "building_collapse",
                          "flood_rescue", "hazmat_incident"):
            self.assertNotIn(forbidden, names)

    def test_firefighter_scenarios_have_no_beach(self):
        cat = rescue.firefighter_robots_catalog()
        self.assertEqual(cat["system"], "firefighter")
        names = {s["scenario"] for s in cat["scenarios"]}
        self.assertFalse(any(n.startswith("beach_") for n in names))
        for expected in ("building_fire", "building_collapse",
                         "flood_rescue", "landslide_rescue",
                         "hazmat_incident"):
            self.assertIn(expected, names)

    def test_role_sets_are_disjoint(self):
        beach = {r["role"] for r in rescue.BEACH_LIFESAVING_ROLES}
        fire = {r["role"] for r in rescue.FIREFIGHTER_ROLES}
        self.assertFalse(beach & fire)

    def test_beach_plan_rejects_firefighter_role_and_scenario(self):
        plan = rescue.beach_lifesaving_mission_plan(
            "building_fire", "praia",
            [{"label": "r", "role": "fire_scout_robot",
              "zone_label": "z"}],
            [{"label": "t", "kind": "fire_thermal_scouting",
              "zone_label": "z"}],
            incident_commander_role="comandante salva-vidas",
            responsible_professional_role="salva-vidas",
            legal_basis_source="official: salva-vidas",
            owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertFalse(plan["moves_robot"])

    def test_firefighter_plan_rejects_beach_role(self):
        plan = rescue.firefighter_mission_plan(
            "building_fire", "predio",
            [{"label": "r", "role": "water_rescue_buoy_robot",
              "zone_label": "z"}],
            [{"label": "t", "kind": "fire_thermal_scouting",
              "zone_label": "z"}],
            incident_commander_role="comandante dos bombeiros",
            responsible_professional_role="bombeiros",
            legal_basis_source="official: corpo de bombeiros",
            owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(any("not part of the firefighter system"
                            in v for v in plan["verify"]))

    def test_rescue_systems_catalog_separates_both(self):
        both = rescue.rescue_systems_catalog()
        self.assertEqual(both["systems"]["beach_lifesaving"]
                         ["scope"], "beach only")
        self.assertIn("fire", both["systems"]["firefighter"]
                      ["scope"])


class TestBeachLifesaving(unittest.TestCase):
    def test_sample_beach_mission_green_red_unassigned(self):
        plan = rescue._sample_beach()
        self.assertEqual(plan["level"], "green")
        self.assertEqual(plan["system"], "beach_lifesaving")
        self.assertEqual(len(plan["professional_tasks"]), 1)
        self.assertIsNone(plan["professional_tasks"][0]
                          ["assigned_to"])
        self.assertFalse(plan["execution_allowed"])
        self.assertFalse(plan["locates_people"])

    def test_beach_plan_requires_commander_and_legal_basis(self):
        plan = rescue.beach_lifesaving_mission_plan(
            "beach_drowning_support", "praia",
            [{"label": "boia", "role": "water_rescue_buoy_robot",
              "zone_label": "mar"}],
            [{"label": "flutuacao", "kind": "flotation_delivery",
              "zone_label": "mar"}],
            owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(any("commander" in v
                            for v in plan["verify"]))
        self.assertTrue(any("official" in v
                            for v in plan["verify"]))

    def test_beach_simulation_shark_is_red_signal_is_yellow(self):
        plan = rescue._sample_beach()
        sim = rescue.beach_lifesaving_simulation_plan(
            plan, events=[{"label": "s", "kind": "possible_signal"}])
        self.assertEqual(sim["events"][0]["level"], "yellow")
        sim = rescue.beach_lifesaving_simulation_plan(
            plan, events=[{"label": "t", "kind": "shark_sighted"}])
        self.assertEqual(sim["level"], "red")
        self.assertTrue(sim["simulated_only"])

    def test_beach_supplies_critical_needs_human_check(self):
        out = rescue.beach_lifesaving_supplies_draft_plan(
            [{"supply_label": "dea", "quantity": 1,
              "unit_label": "unidade", "zone_label": "posto",
              "critical": True}],
            owner_approved=True)
        self.assertEqual(out["level"], "yellow")


class TestFirefighter(unittest.TestCase):
    def test_sample_firefighter_mission_green(self):
        plan = rescue._sample_firefighter()
        self.assertEqual(plan["level"], "green")
        self.assertEqual(plan["system"], "firefighter")
        self.assertEqual(plan["scenario"], "flood_rescue")
        self.assertEqual(len(plan["professional_tasks"]), 1)
        self.assertIsNone(plan["professional_tasks"][0]
                          ["assigned_to"])

    def test_firefighter_simulation_water_rising_red(self):
        sim = rescue.firefighter_simulation_plan(
            rescue._sample_firefighter(),
            events=[{"label": "a", "kind": "water_rising"}])
        self.assertEqual(sim["level"], "red")
        self.assertTrue(sim["simulated_only"])
        self.assertFalse(sim["commands_real_robot"])

    def test_wrong_system_plan_rejected_in_simulation(self):
        sim = rescue.firefighter_simulation_plan(
            rescue._sample_beach())
        self.assertEqual(sim["level"], "yellow")

    def test_safety_gate_green_commands_nothing(self):
        gate = rescue.firefighter_safety_gate_plan(
            {name: True for name in rescue._GATE_REQUIRED},
            incident_commander_role="comandante dos bombeiros",
            responsible_professional_role="equipe de resgate",
            official_sources=["official: corpo de bombeiros"])
        self.assertEqual(gate["level"], "green")
        self.assertFalse(gate["execution_allowed"])

    def test_secret_and_dangerous_refused_without_echo(self):
        out = rescue.firefighter_mission_plan(
            "building_fire", "predio",
            [{"label": "r", "role": "fire_scout_robot",
              "zone_label": "z"}],
            [{"label": "api_key=abc123", 
              "kind": "fire_thermal_scouting", "zone_label": "z"}],
            incident_commander_role="comandante",
            responsible_professional_role="bombeiros",
            legal_basis_source="official: bombeiros",
            owner_approved=True)
        self.assertEqual(out["level"], "red")
        self.assertNotIn("abc123", str(out))

    def test_self_check(self):
        result = rescue.run_all_tests()
        self.assertTrue(result["ok"])
        self.assertEqual(result["passed"], result["checks"])


if __name__ == "__main__":
    unittest.main()
