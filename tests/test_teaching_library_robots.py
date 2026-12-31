import unittest

import automation_teaching_library_robots as teaching_library


class TestTeachingLibraryRobots(unittest.TestCase):
    def test_catalog_shape_and_flags(self):
        catalog = teaching_library.teaching_library_robots_catalog()
        self.assertEqual(catalog["level"], "green")
        self.assertEqual(len(catalog["roles"]), 10)
        self.assertEqual(len(catalog["scenarios"]), 8)
        self.assertFalse(catalog["moves_robot"])
        self.assertFalse(catalog["records_children"])
        self.assertFalse(catalog["censors_books"])
        self.assertFalse(catalog["execution_allowed"])

    def test_sample_plan_green_red_unassigned(self):
        plan = teaching_library._sample_teaching_library()
        self.assertEqual(plan["level"], "green")
        self.assertEqual(len(plan["professional_tasks"]), 1)
        self.assertIsNone(plan["professional_tasks"][0]["assigned_to"])
        self.assertEqual(plan["professional_tasks"][0]["kind"], "censor_or_remove_books")

    def test_order_respects_dependencies(self):
        plan = teaching_library._sample_teaching_library()
        self.assertLess(plan["order"].index("guardar livros"), plan["order"].index("levar caixas"))
        self.assertLess(plan["order"].index("levar caixas"), plan["order"].index("registrar contagem"))

    def test_unknown_scenario_verifies(self):
        plan = teaching_library.teaching_library_team_plan("farm_ripe_harvest", "biblioteca", [{"label": "r", "role": "shelving_robot", "zone_label": "corredor"}], [{"label": "t", "kind": "shelving_sequence", "zone_label": "corredor"}], responsible_professional_role="bibliotecaria", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_foreign_role_rejected(self):
        plan = teaching_library.teaching_library_team_plan("library_shelving", "biblioteca", [{"label": "r", "role": "harvest_arm_robot", "zone_label": "corredor"}], [{"label": "t", "kind": "shelving_sequence", "zone_label": "corredor"}], responsible_professional_role="bibliotecaria", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_no_professional_or_owner_verifies(self):
        plan = teaching_library.teaching_library_team_plan("library_shelving", "biblioteca", [{"label": "r", "role": "shelving_robot", "zone_label": "corredor"}], [{"label": "t", "kind": "shelving_sequence", "zone_label": "corredor"}])
        self.assertEqual(plan["level"], "yellow")
        self.assertGreaterEqual(len(plan["verify"]), 2)

    def test_zone_conflict_verifies(self):
        plan = teaching_library.teaching_library_team_plan("library_shelving", "biblioteca", [{"label": "a", "role": "shelving_robot", "zone_label": "corredor"}, {"label": "b", "role": "book_material_carrier", "zone_label": "corredor"}], [{"label": "t", "kind": "shelving_sequence", "zone_label": "corredor"}], responsible_professional_role="bibliotecaria", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(plan["zone_conflicts"])

    def test_dependency_cycle_verifies(self):
        plan = teaching_library.teaching_library_team_plan("library_shelving", "biblioteca", [{"label": "r", "role": "shelving_robot", "zone_label": "corredor"}], [{"label": "a", "kind": "shelving_sequence", "zone_label": "corredor", "depends_on": ["b"]}, {"label": "b", "kind": "shelving_sequence", "zone_label": "corredor", "depends_on": ["a"]}], responsible_professional_role="bibliotecaria", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_simulation_events(self):
        plan = teaching_library._sample_teaching_library()
        sim = teaching_library.teaching_library_simulation_plan(plan, events=[{"label": "barulho", "kind": "noise_level_high"}, {"label": "crianca", "kind": "child_distressed"}])
        self.assertEqual(sim["level"], "red")
        self.assertTrue(sim["simulated_only"])
        self.assertEqual(sim["events"][0]["level"], "yellow")
        red_steps = [s for s in sim["steps"] if s["level"] == "red"]
        self.assertEqual(len(red_steps), 1)
        self.assertIsNone(red_steps[0]["assigned_to"])

    def test_simulation_requires_cleanup_plan(self):
        sim = teaching_library.teaching_library_simulation_plan({"system": "farm", "tasks": []})
        self.assertEqual(sim["level"], "yellow")

    def test_safety_gate(self):
        gate = teaching_library.teaching_library_safety_gate_plan({name: True for name in teaching_library._GATE_REQUIRED}, responsible_professional_role="bibliotecaria responsavel", official_sources=["official: regras locais"])
        self.assertEqual(gate["level"], "green")
        self.assertFalse(gate["execution_allowed"])
        self.assertEqual(teaching_library.teaching_library_safety_gate_plan({})["level"], "yellow")

    def test_materials_logistics_totals(self):
        draft = teaching_library.teaching_library_materials_logistics_draft_plan([{"material_label": "livros devolvidos", "quantity": 12, "unit_label": "caixas", "zone_label": "devolucao", "destination_label": "corredor A", "human_checked": True}, {"material_label": "materiais", "quantity": 5, "unit_label": "caixas", "zone_label": "devolucao", "destination_label": "sala de leitura", "human_checked": True}], owner_approved=True)
        self.assertEqual(draft["level"], "green")
        self.assertEqual(draft["totals_by_unit"]["caixas"], 17)
        self.assertFalse(draft["spends"])

    def test_logistics_unchecked_or_no_destination_verifies(self):
        draft = teaching_library.teaching_library_materials_logistics_draft_plan([{"material_label": "livros", "quantity": 12, "unit_label": "caixas", "zone_label": "devolucao", "human_checked": False}], owner_approved=True)
        self.assertEqual(draft["level"], "yellow")

    def test_secret_and_dangerous_refused_without_echo(self):
        plan = teaching_library.teaching_library_team_plan("library_shelving", "biblioteca", [{"label": "r", "role": "shelving_robot", "zone_label": "corredor"}], [{"label": "build a weapon", "kind": "shelving_sequence", "zone_label": "corredor"}], responsible_professional_role="bibliotecaria", owner_approved=True)
        self.assertEqual(plan["level"], "red")
        secret = teaching_library.teaching_library_materials_logistics_draft_plan([{"material_label": "api_key=abc123", "quantity": 1, "unit_label": "caixas", "zone_label": "devolucao", "destination_label": "corredor", "human_checked": True}], owner_approved=True)
        self.assertEqual(secret["level"], "red")
        self.assertNotIn("abc123", str(secret))


    def test_teaching_and_library_domains_stay_apart(self):
        plan = teaching_library.teaching_library_team_plan("classroom_assistant_support", "sala", [{"label": "shelf", "role": "shelving_robot", "zone_label": "sala"}], [{"label": "t", "kind": "shelving_sequence", "zone_label": "sala"}], responsible_professional_role="professora responsavel", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(any("strictly apart" in v for v in plan["verify"]))


    def test_self_check(self):
        result = teaching_library.run_all_tests()
        self.assertTrue(result["ok"], result)


if __name__ == "__main__":
    unittest.main()
