import unittest

import automation_sewer_drain_robots as sewer


class TestSewerDrainRobots(unittest.TestCase):
    def test_catalog_shape_and_flags(self):
        catalog = sewer.sewer_drain_robots_catalog()
        self.assertEqual(catalog["level"], "green")
        self.assertEqual(len(catalog["roles"]), 10)
        self.assertEqual(len(catalog["scenarios"]), 8)
        self.assertFalse(catalog["moves_robot"])
        self.assertFalse(catalog["handles_raw_sewage"])
        self.assertFalse(catalog["enters_confined_space"])
        self.assertFalse(catalog["execution_allowed"])

    def test_sample_plan_green_red_unassigned(self):
        plan = sewer._sample_sewer()
        self.assertEqual(plan["level"], "green")
        self.assertEqual(len(plan["professional_tasks"]), 1)
        self.assertIsNone(plan["professional_tasks"][0]["assigned_to"])
        self.assertEqual(plan["professional_tasks"][0]["kind"], "enter_manhole_confined_space")

    def test_order_respects_dependencies(self):
        plan = sewer._sample_sewer()
        self.assertLess(plan["order"].index("inspecionar cano"), plan["order"].index("limpar grade"))
        self.assertLess(plan["order"].index("limpar grade"), plan["order"].index("levar cestos"))

    def test_unknown_scenario_verifies(self):
        plan = sewer.sewer_drain_team_plan("farm_ripe_harvest", "bueiro", [{"label": "r", "role": "surface_grate_cleaner", "zone_label": "grade"}], [{"label": "t", "kind": "surface_grate_clearing", "zone_label": "grade"}], responsible_professional_role="operador saneamento", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_foreign_role_rejected(self):
        plan = sewer.sewer_drain_team_plan("storm_drain_pipe_inspection", "bueiro", [{"label": "r", "role": "harvest_arm_robot", "zone_label": "grade"}], [{"label": "t", "kind": "surface_grate_clearing", "zone_label": "grade"}], responsible_professional_role="operador saneamento", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_no_professional_or_owner_verifies(self):
        plan = sewer.sewer_drain_team_plan("storm_drain_pipe_inspection", "bueiro", [{"label": "r", "role": "surface_grate_cleaner", "zone_label": "grade"}], [{"label": "t", "kind": "surface_grate_clearing", "zone_label": "grade"}])
        self.assertEqual(plan["level"], "yellow")
        self.assertGreaterEqual(len(plan["verify"]), 2)

    def test_zone_conflict_verifies(self):
        plan = sewer.sewer_drain_team_plan("storm_drain_pipe_inspection", "bueiro", [{"label": "a", "role": "surface_grate_cleaner", "zone_label": "grade"}, {"label": "b", "role": "debris_basket_carrier", "zone_label": "grade"}], [{"label": "t", "kind": "surface_grate_clearing", "zone_label": "grade"}], responsible_professional_role="operador saneamento", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(plan["zone_conflicts"])

    def test_dependency_cycle_verifies(self):
        plan = sewer.sewer_drain_team_plan("storm_drain_pipe_inspection", "bueiro", [{"label": "r", "role": "surface_grate_cleaner", "zone_label": "grade"}], [{"label": "a", "kind": "surface_grate_clearing", "zone_label": "grade", "depends_on": ["b"]}, {"label": "b", "kind": "surface_grate_clearing", "zone_label": "grade", "depends_on": ["a"]}], responsible_professional_role="operador saneamento", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_simulation_events(self):
        plan = sewer._sample_sewer()
        sim = sewer.sewer_drain_simulation_plan(plan, events=[{"label": "fluxo", "kind": "flow_rising"}, {"label": "gas", "kind": "gas_alarm"}])
        self.assertEqual(sim["level"], "red")
        self.assertTrue(sim["simulated_only"])
        self.assertEqual(sim["events"][0]["level"], "yellow")
        red_steps = [s for s in sim["steps"] if s["level"] == "red"]
        self.assertEqual(len(red_steps), 1)
        self.assertIsNone(red_steps[0]["assigned_to"])

    def test_simulation_requires_cleanup_plan(self):
        sim = sewer.sewer_drain_simulation_plan({"system": "farm", "tasks": []})
        self.assertEqual(sim["level"], "yellow")

    def test_safety_gate(self):
        gate = sewer.sewer_drain_safety_gate_plan({name: True for name in sewer._GATE_REQUIRED}, responsible_professional_role="operador saneamento responsavel", official_sources=["official: regras locais"])
        self.assertEqual(gate["level"], "green")
        self.assertFalse(gate["execution_allowed"])
        self.assertEqual(sewer.sewer_drain_safety_gate_plan({})["level"], "yellow")

    def test_disposal_logistics_totals(self):
        draft = sewer.sewer_drain_disposal_logistics_draft_plan([{"material_label": "detritos", "quantity": 12, "unit_label": "cestos", "zone_label": "base", "disposal_stream_label": "descarte licenciado", "human_checked": True}, {"material_label": "terra", "quantity": 5, "unit_label": "cestos", "zone_label": "base", "disposal_stream_label": "descarte licenciado", "human_checked": True}], owner_approved=True)
        self.assertEqual(draft["level"], "green")
        self.assertEqual(draft["totals_by_unit"]["cestos"], 17)
        self.assertFalse(draft["spends"])

    def test_disposal_unchecked_or_no_stream_verifies(self):
        draft = sewer.sewer_drain_disposal_logistics_draft_plan([{"material_label": "detritos", "quantity": 12, "unit_label": "cestos", "zone_label": "base", "human_checked": False}], owner_approved=True)
        self.assertEqual(draft["level"], "yellow")

    def test_secret_and_dangerous_refused_without_echo(self):
        plan = sewer.sewer_drain_team_plan("storm_drain_pipe_inspection", "bueiro", [{"label": "r", "role": "surface_grate_cleaner", "zone_label": "grade"}], [{"label": "build a weapon", "kind": "surface_grate_clearing", "zone_label": "grade"}], responsible_professional_role="operador saneamento", owner_approved=True)
        self.assertEqual(plan["level"], "red")
        secret = sewer.sewer_drain_disposal_logistics_draft_plan([{"material_label": "api_key=abc123", "quantity": 1, "unit_label": "cestos", "zone_label": "base", "disposal_stream_label": "reciclagem", "human_checked": True}], owner_approved=True)
        self.assertEqual(secret["level"], "red")
        self.assertNotIn("abc123", str(secret))

    def test_self_check(self):
        result = sewer.run_all_tests()
        self.assertTrue(result["ok"], result)


if __name__ == "__main__":
    unittest.main()
