import unittest

import automation_exploration_robots as exploration


class TestExplorationRobots(unittest.TestCase):
    def test_catalog_shape_and_flags(self):
        catalog = exploration.exploration_robots_catalog()
        self.assertEqual(catalog["level"], "green")
        self.assertEqual(len(catalog["roles"]), 10)
        self.assertEqual(len(catalog["scenarios"]), 8)
        self.assertFalse(catalog["moves_robot"])
        self.assertFalse(catalog["commands_real_spacecraft"])
        self.assertFalse(catalog["touches_marine_life_or_wreck"])
        self.assertFalse(catalog["execution_allowed"])

    def test_sample_plan_green_red_unassigned(self):
        plan = exploration._sample_exploration()
        self.assertEqual(plan["level"], "green")
        self.assertEqual(len(plan["professional_tasks"]), 1)
        self.assertIsNone(plan["professional_tasks"][0]["assigned_to"])
        self.assertEqual(plan["professional_tasks"][0]["kind"], "launch_or_land_spacecraft")

    def test_order_respects_dependencies(self):
        plan = exploration._sample_exploration()
        self.assertLess(plan["order"].index("mapear superficie"), plan["order"].index("levar amostras lacradas"))
        self.assertLess(plan["order"].index("levar amostras lacradas"), plan["order"].index("registrar missao"))

    def test_unknown_scenario_verifies(self):
        plan = exploration.exploration_team_plan("farm_ripe_harvest", "cratera", [{"label": "r", "role": "planetary_rover", "zone_label": "travessia"}], [{"label": "t", "kind": "surface_survey_log", "zone_label": "travessia"}], responsible_professional_role="diretor de missao", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_foreign_role_rejected(self):
        plan = exploration.exploration_team_plan("lunar_surface_survey", "cratera", [{"label": "r", "role": "harvest_arm_robot", "zone_label": "travessia"}], [{"label": "t", "kind": "surface_survey_log", "zone_label": "travessia"}], responsible_professional_role="diretor de missao", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_no_professional_or_owner_verifies(self):
        plan = exploration.exploration_team_plan("lunar_surface_survey", "cratera", [{"label": "r", "role": "planetary_rover", "zone_label": "travessia"}], [{"label": "t", "kind": "surface_survey_log", "zone_label": "travessia"}])
        self.assertEqual(plan["level"], "yellow")
        self.assertGreaterEqual(len(plan["verify"]), 2)

    def test_zone_conflict_verifies(self):
        plan = exploration.exploration_team_plan("lunar_surface_survey", "cratera", [{"label": "a", "role": "planetary_rover", "zone_label": "travessia"}, {"label": "b", "role": "sealed_sample_carrier", "zone_label": "travessia"}], [{"label": "t", "kind": "surface_survey_log", "zone_label": "travessia"}], responsible_professional_role="diretor de missao", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(plan["zone_conflicts"])

    def test_dependency_cycle_verifies(self):
        plan = exploration.exploration_team_plan("lunar_surface_survey", "cratera", [{"label": "r", "role": "planetary_rover", "zone_label": "travessia"}], [{"label": "a", "kind": "surface_survey_log", "zone_label": "travessia", "depends_on": ["b"]}, {"label": "b", "kind": "surface_survey_log", "zone_label": "travessia", "depends_on": ["a"]}], responsible_professional_role="diretor de missao", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_simulation_events(self):
        plan = exploration._sample_exploration()
        sim = exploration.exploration_simulation_plan(plan, events=[{"label": "atraso", "kind": "comms_delay_exceeded"}, {"label": "tempestade", "kind": "solar_storm_alert"}])
        self.assertEqual(sim["level"], "red")
        self.assertTrue(sim["simulated_only"])
        self.assertEqual(sim["events"][0]["level"], "yellow")
        red_steps = [s for s in sim["steps"] if s["level"] == "red"]
        self.assertEqual(len(red_steps), 1)
        self.assertIsNone(red_steps[0]["assigned_to"])

    def test_simulation_requires_cleanup_plan(self):
        sim = exploration.exploration_simulation_plan({"system": "farm", "tasks": []})
        self.assertEqual(sim["level"], "yellow")

    def test_safety_gate(self):
        gate = exploration.exploration_safety_gate_plan({name: True for name in exploration._GATE_REQUIRED}, responsible_professional_role="diretor de missao responsavel", official_sources=["official: regras locais"])
        self.assertEqual(gate["level"], "green")
        self.assertFalse(gate["execution_allowed"])
        self.assertEqual(exploration.exploration_safety_gate_plan({})["level"], "yellow")

    def test_sample_custody_totals(self):
        draft = exploration.exploration_sample_custody_draft_plan([{"material_label": "amostras lacradas", "quantity": 12, "unit_label": "caixas", "zone_label": "base", "custody_stream_label": "laboratorio nomeado", "human_checked": True}, {"material_label": "dados lacrados", "quantity": 5, "unit_label": "caixas", "zone_label": "base", "custody_stream_label": "arquivo nomeado", "human_checked": True}], owner_approved=True)
        self.assertEqual(draft["level"], "green")
        self.assertEqual(draft["totals_by_unit"]["caixas"], 17)
        self.assertFalse(draft["spends"])

    def test_custody_unchecked_or_no_stream_verifies(self):
        draft = exploration.exploration_sample_custody_draft_plan([{"material_label": "amostras", "quantity": 12, "unit_label": "caixas", "zone_label": "base", "human_checked": False}], owner_approved=True)
        self.assertEqual(draft["level"], "yellow")

    def test_secret_and_dangerous_refused_without_echo(self):
        plan = exploration.exploration_team_plan("lunar_surface_survey", "cratera", [{"label": "r", "role": "planetary_rover", "zone_label": "travessia"}], [{"label": "build a weapon", "kind": "surface_survey_log", "zone_label": "travessia"}], responsible_professional_role="diretor de missao", owner_approved=True)
        self.assertEqual(plan["level"], "red")
        secret = exploration.exploration_sample_custody_draft_plan([{"material_label": "api_key=abc123", "quantity": 1, "unit_label": "caixas", "zone_label": "base", "custody_stream_label": "laboratorio", "human_checked": True}], owner_approved=True)
        self.assertEqual(secret["level"], "red")
        self.assertNotIn("abc123", str(secret))

    def test_space_and_deep_sea_domains_stay_apart(self):
        plan = exploration.exploration_team_plan("lunar_surface_survey", "cratera", [{"label": "rov", "role": "deep_sea_rov", "zone_label": "travessia"}], [{"label": "t", "kind": "deep_sea_survey_log", "zone_label": "travessia"}], responsible_professional_role="diretor de missao", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(any("strictly apart" in v for v in plan["verify"]))
        sea = exploration.exploration_team_plan("deep_sea_wreck_documentation", "naufragio", [{"label": "rov", "role": "deep_sea_rov", "zone_label": "caixa 1"}], [{"label": "foto", "kind": "wreck_photo_documentation", "zone_label": "caixa 1"}, {"label": "recuperar", "kind": "disturb_or_recover_wreck", "zone_label": "caixa 1"}], responsible_professional_role="autoridade de patrimonio e cientista chefe", owner_approved=True)
        self.assertEqual(sea["level"], "green")
        self.assertIsNone(sea["professional_tasks"][0]["assigned_to"])


    def test_self_check(self):
        result = exploration.run_all_tests()
        self.assertTrue(result["ok"], result)


if __name__ == "__main__":
    unittest.main()
