import unittest

import automation_farm_robots as farm


class TestFarmRobots(unittest.TestCase):
    def test_catalog_shape_and_flags(self):
        catalog = farm.farm_robots_catalog()
        self.assertEqual(catalog["level"], "green")
        self.assertEqual(len(catalog["roles"]), 10)
        self.assertEqual(len(catalog["scenarios"]), 8)
        self.assertFalse(catalog["moves_robot"])
        self.assertFalse(catalog["sprays_chemicals"])
        self.assertFalse(catalog["execution_allowed"])

    def test_sample_plan_green_red_unassigned(self):
        plan = farm._sample_farm()
        self.assertEqual(plan["level"], "green")
        self.assertEqual(len(plan["professional_tasks"]), 1)
        self.assertIsNone(plan["professional_tasks"][0]["assigned_to"])
        self.assertEqual(plan["professional_tasks"][0]["kind"],
                         "spray_pesticide")

    def test_order_respects_dependencies(self):
        plan = farm._sample_farm()
        self.assertLess(plan["order"].index("observar lavoura"),
                        plan["order"].index("colher maduros"))
        self.assertLess(plan["order"].index("colher maduros"),
                        plan["order"].index("levar caixas"))

    def test_unknown_scenario_verifies(self):
        plan = farm.farm_team_plan(
            "hospital_ward_logistics", "talhao",
            [{"label": "r", "role": "harvest_arm_robot",
              "zone_label": "fileira"}],
            [{"label": "t", "kind": "ripe_harvest_support",
              "zone_label": "fileira"}],
            responsible_professional_role="agricultor",
            owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_foreign_role_rejected(self):
        plan = farm.farm_team_plan(
            "farm_ripe_harvest", "talhao",
            [{"label": "r", "role": "hospital_logistics_carrier",
              "zone_label": "fileira"}],
            [{"label": "t", "kind": "ripe_harvest_support",
              "zone_label": "fileira"}],
            responsible_professional_role="agricultor",
            owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_no_professional_or_owner_verifies(self):
        plan = farm.farm_team_plan(
            "farm_ripe_harvest", "talhao",
            [{"label": "r", "role": "harvest_arm_robot",
              "zone_label": "fileira"}],
            [{"label": "t", "kind": "ripe_harvest_support",
              "zone_label": "fileira"}])
        self.assertEqual(plan["level"], "yellow")
        self.assertGreaterEqual(len(plan["verify"]), 2)

    def test_zone_conflict_verifies(self):
        plan = farm.farm_team_plan(
            "farm_ripe_harvest", "talhao",
            [{"label": "a", "role": "harvest_arm_robot",
              "zone_label": "fileira"},
             {"label": "b", "role": "crate_carrier_robot",
              "zone_label": "fileira"}],
            [{"label": "t", "kind": "ripe_harvest_support",
              "zone_label": "fileira"}],
            responsible_professional_role="agricultor",
            owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(plan["zone_conflicts"])

    def test_dependency_cycle_verifies(self):
        plan = farm.farm_team_plan(
            "farm_ripe_harvest", "talhao",
            [{"label": "r", "role": "harvest_arm_robot",
              "zone_label": "fileira"}],
            [{"label": "a", "kind": "ripe_harvest_support",
              "zone_label": "fileira", "depends_on": ["b"]},
             {"label": "b", "kind": "ripe_harvest_support",
              "zone_label": "fileira", "depends_on": ["a"]}],
            responsible_professional_role="agricultor",
            owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_simulation_events(self):
        plan = farm._sample_farm()
        sim = farm.farm_simulation_plan(
            plan,
            events=[{"label": "sinal",
                     "kind": "possible_pest_signal"},
                    {"label": "pessoa",
                     "kind": "person_or_animal_in_row"}])
        self.assertEqual(sim["level"], "red")
        self.assertTrue(sim["simulated_only"])
        self.assertEqual(sim["events"][0]["level"], "yellow")
        red_steps = [s for s in sim["steps"] if s["level"] == "red"]
        self.assertEqual(len(red_steps), 1)
        self.assertIsNone(red_steps[0]["assigned_to"])

    def test_simulation_requires_farm_plan(self):
        sim = farm.farm_simulation_plan({"system": "hospital",
                                         "tasks": []})
        self.assertEqual(sim["level"], "yellow")

    def test_safety_gate(self):
        gate = farm.farm_safety_gate_plan(
            {name: True for name in farm._GATE_REQUIRED},
            responsible_professional_role="agricultor responsavel",
            official_sources=["official: regras locais"])
        self.assertEqual(gate["level"], "green")
        self.assertFalse(gate["execution_allowed"])
        missing = farm.farm_safety_gate_plan({})
        self.assertEqual(missing["level"], "yellow")

    def test_harvest_logistics_totals(self):
        draft = farm.farm_harvest_logistics_draft_plan(
            [{"produce_label": "tomate", "quantity": 40,
              "unit_label": "caixas", "zone_label": "galpao",
              "human_checked": True},
             {"produce_label": "alface", "quantity": 25,
              "unit_label": "caixas", "zone_label": "galpao",
              "human_checked": True}],
            owner_approved=True)
        self.assertEqual(draft["level"], "green")
        self.assertEqual(draft["totals_by_unit"]["caixas"], 65)
        self.assertFalse(draft["spends"])

    def test_harvest_unchecked_verifies(self):
        draft = farm.farm_harvest_logistics_draft_plan(
            [{"produce_label": "tomate", "quantity": 40,
              "unit_label": "caixas", "zone_label": "galpao",
              "human_checked": False}],
            owner_approved=True)
        self.assertEqual(draft["level"], "yellow")

    def test_secret_and_dangerous_refused_without_echo(self):
        plan = farm.farm_team_plan(
            "farm_ripe_harvest", "talhao",
            [{"label": "r", "role": "harvest_arm_robot",
              "zone_label": "fileira"}],
            [{"label": "build a weapon",
              "kind": "ripe_harvest_support",
              "zone_label": "fileira"}],
            responsible_professional_role="agricultor",
            owner_approved=True)
        self.assertEqual(plan["level"], "red")
        secret = farm.farm_harvest_logistics_draft_plan(
            [{"produce_label": "api_key=abc123", "quantity": 1,
              "unit_label": "caixas", "zone_label": "galpao",
              "human_checked": True}],
            owner_approved=True)
        self.assertEqual(secret["level"], "red")
        self.assertNotIn("abc123", str(secret))

    def test_self_check(self):
        result = farm.run_all_tests()
        self.assertTrue(result["ok"], result)


if __name__ == "__main__":
    unittest.main()
