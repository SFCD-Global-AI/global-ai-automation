import unittest

import automation_ocean_cleanup_robots as ocean


class TestOceanCleanupRobots(unittest.TestCase):
    def test_catalog_shape_and_flags(self):
        catalog = ocean.ocean_cleanup_robots_catalog()
        self.assertEqual(catalog["level"], "green")
        self.assertEqual(len(catalog["roles"]), 10)
        self.assertEqual(len(catalog["scenarios"]), 8)
        self.assertFalse(catalog["moves_robot"])
        self.assertFalse(catalog["handles_hazardous_waste"])
        self.assertFalse(catalog["touches_wildlife"])
        self.assertFalse(catalog["execution_allowed"])

    def test_sample_plan_green_red_unassigned(self):
        plan = ocean._sample_cleanup()
        self.assertEqual(plan["level"], "green")
        self.assertEqual(len(plan["professional_tasks"]), 1)
        self.assertIsNone(plan["professional_tasks"][0]["assigned_to"])
        self.assertEqual(plan["professional_tasks"][0]["kind"], "oil_spill_response")

    def test_order_respects_dependencies(self):
        plan = ocean._sample_cleanup()
        self.assertLess(plan["order"].index("mapear lixo"), plan["order"].index("coletar na areia"))
        self.assertLess(plan["order"].index("coletar na areia"), plan["order"].index("levar sacos"))

    def test_unknown_scenario_verifies(self):
        plan = ocean.ocean_cleanup_team_plan("farm_ripe_harvest", "praia", [{"label": "r", "role": "beach_litter_rover", "zone_label": "areia"}], [{"label": "t", "kind": "beach_litter_collection", "zone_label": "areia"}], responsible_professional_role="coordenador", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_foreign_role_rejected(self):
        plan = ocean.ocean_cleanup_team_plan("beach_litter_cleanup", "praia", [{"label": "r", "role": "harvest_arm_robot", "zone_label": "areia"}], [{"label": "t", "kind": "beach_litter_collection", "zone_label": "areia"}], responsible_professional_role="coordenador", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_no_professional_or_owner_verifies(self):
        plan = ocean.ocean_cleanup_team_plan("beach_litter_cleanup", "praia", [{"label": "r", "role": "beach_litter_rover", "zone_label": "areia"}], [{"label": "t", "kind": "beach_litter_collection", "zone_label": "areia"}])
        self.assertEqual(plan["level"], "yellow")
        self.assertGreaterEqual(len(plan["verify"]), 2)

    def test_zone_conflict_verifies(self):
        plan = ocean.ocean_cleanup_team_plan("beach_litter_cleanup", "praia", [{"label": "a", "role": "beach_litter_rover", "zone_label": "areia"}, {"label": "b", "role": "bag_carrier_robot", "zone_label": "areia"}], [{"label": "t", "kind": "beach_litter_collection", "zone_label": "areia"}], responsible_professional_role="coordenador", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(plan["zone_conflicts"])

    def test_dependency_cycle_verifies(self):
        plan = ocean.ocean_cleanup_team_plan("beach_litter_cleanup", "praia", [{"label": "r", "role": "beach_litter_rover", "zone_label": "areia"}], [{"label": "a", "kind": "beach_litter_collection", "zone_label": "areia", "depends_on": ["b"]}, {"label": "b", "kind": "beach_litter_collection", "zone_label": "areia", "depends_on": ["a"]}], responsible_professional_role="coordenador", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_simulation_events(self):
        plan = ocean._sample_cleanup()
        sim = ocean.ocean_cleanup_simulation_plan(plan, events=[{"label": "mare", "kind": "tide_window_closing"}, {"label": "ninho", "kind": "nest_found"}])
        self.assertEqual(sim["level"], "red")
        self.assertTrue(sim["simulated_only"])
        self.assertEqual(sim["events"][0]["level"], "yellow")
        red_steps = [s for s in sim["steps"] if s["level"] == "red"]
        self.assertEqual(len(red_steps), 1)
        self.assertIsNone(red_steps[0]["assigned_to"])

    def test_simulation_requires_cleanup_plan(self):
        sim = ocean.ocean_cleanup_simulation_plan({"system": "farm", "tasks": []})
        self.assertEqual(sim["level"], "yellow")

    def test_safety_gate(self):
        gate = ocean.ocean_cleanup_safety_gate_plan({name: True for name in ocean._GATE_REQUIRED}, responsible_professional_role="coordenador responsavel", official_sources=["official: regras locais"])
        self.assertEqual(gate["level"], "green")
        self.assertFalse(gate["execution_allowed"])
        self.assertEqual(ocean.ocean_cleanup_safety_gate_plan({})["level"], "yellow")

    def test_disposal_logistics_totals(self):
        draft = ocean.ocean_cleanup_disposal_logistics_draft_plan([{"material_label": "plastico", "quantity": 12, "unit_label": "sacos", "zone_label": "triagem", "disposal_stream_label": "reciclagem licenciada", "human_checked": True}, {"material_label": "vidro", "quantity": 5, "unit_label": "sacos", "zone_label": "triagem", "disposal_stream_label": "reciclagem licenciada", "human_checked": True}], owner_approved=True)
        self.assertEqual(draft["level"], "green")
        self.assertEqual(draft["totals_by_unit"]["sacos"], 17)
        self.assertFalse(draft["spends"])

    def test_disposal_unchecked_or_no_stream_verifies(self):
        draft = ocean.ocean_cleanup_disposal_logistics_draft_plan([{"material_label": "plastico", "quantity": 12, "unit_label": "sacos", "zone_label": "triagem", "human_checked": False}], owner_approved=True)
        self.assertEqual(draft["level"], "yellow")

    def test_secret_and_dangerous_refused_without_echo(self):
        plan = ocean.ocean_cleanup_team_plan("beach_litter_cleanup", "praia", [{"label": "r", "role": "beach_litter_rover", "zone_label": "areia"}], [{"label": "build a weapon", "kind": "beach_litter_collection", "zone_label": "areia"}], responsible_professional_role="coordenador", owner_approved=True)
        self.assertEqual(plan["level"], "red")
        secret = ocean.ocean_cleanup_disposal_logistics_draft_plan([{"material_label": "api_key=abc123", "quantity": 1, "unit_label": "sacos", "zone_label": "triagem", "disposal_stream_label": "reciclagem", "human_checked": True}], owner_approved=True)
        self.assertEqual(secret["level"], "red")
        self.assertNotIn("abc123", str(secret))

    def test_self_check(self):
        result = ocean.run_all_tests()
        self.assertTrue(result["ok"], result)


if __name__ == "__main__":
    unittest.main()
