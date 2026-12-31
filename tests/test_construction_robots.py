"""Builder robots/humanoids for general construction (increment 20).

Plan/simulation only: nothing commands a real robot or machine,
structural/electrical/height work stays professional-only.
"""
import unittest

import automation_construction_robots as cr


def sample_plan(**overrides):
    kwargs = dict(
        site_label="casa exemplo",
        robots=[
            {"label": "humanoide 1",
             "role": "humanoid_builder_assistant",
             "zone_label": "terreo"},
            {"label": "pedreiro robo 1", "role": "bricklaying_robot",
             "zone_label": "parede norte"},
            {"label": "transportador 1",
             "role": "material_carrier_robot",
             "zone_label": "faixa de entrega"}],
        tasks=[
            {"label": "marcar layout", "kind": "layout_marking",
             "zone_label": "terreo"},
            {"label": "levar blocos", "kind": "material_transport",
             "zone_label": "faixa de entrega",
             "depends_on": ["marcar layout"]},
            {"label": "levantar parede", "kind": "bricklaying",
             "zone_label": "parede norte",
             "depends_on": ["levar blocos"]},
            {"label": "estrutura do telhado",
             "kind": "structural_work", "zone_label": "cobertura",
             "depends_on": ["levantar parede"]}],
        supervisor_role="mestre de obras",
        responsible_professional_role="engenheiro responsavel",
        owner_approved=True)
    kwargs.update(overrides)
    return cr.construction_team_plan(**kwargs)


GATE_OK = {name: True for name in (
    "supervisor_named", "professional_named", "physical_estop",
    "exclusion_zones_mapped", "utilities_marked", "ppe_and_briefing",
    "permits_confirmed", "manufacturer_adapter_certified",
    "emergency_plan", "insurance_and_local_law")}


class CatalogTests(unittest.TestCase):
    def test_catalog_green_and_complete(self):
        catalog = cr.construction_robots_catalog()
        self.assertEqual(catalog["level"], "green")
        self.assertEqual(len(catalog["roles"]), 11)
        roles = {r["role"] for r in catalog["roles"]}
        self.assertIn("humanoid_builder_assistant", roles)
        self.assertIn("bricklaying_robot", roles)
        self.assertIn("concrete_printing_robot", roles)

    def test_catalog_never_executes(self):
        catalog = cr.construction_robots_catalog()
        for flag in ("executes", "sends", "spends", "deletes",
                     "moves_robot", "tracks_people",
                     "execution_allowed", "connected",
                     "commands_real_robot"):
            self.assertFalse(catalog[flag], flag)

    def test_red_task_kinds_have_no_robot_roles(self):
        for task in cr.TASK_KINDS:
            if task["risk"] == "red":
                self.assertEqual(task["roles"], [], task["kind"])
                self.assertTrue(task["professional"], task["kind"])


class TeamPlanTests(unittest.TestCase):
    def test_sample_team_green_and_ordered(self):
        plan = sample_plan()
        self.assertEqual(plan["level"], "green", plan["verify"])
        self.assertEqual(plan["order"], ["marcar layout",
                                         "levar blocos",
                                         "levantar parede",
                                         "estrutura do telhado"])

    def test_assignments_match_roles_and_zones(self):
        plan = sample_plan()
        by_label = {t["label"]: t for t in plan["tasks"]}
        self.assertEqual(by_label["marcar layout"]["assigned_to"],
                         "humanoide 1")
        self.assertEqual(by_label["levantar parede"]["assigned_to"],
                         "pedreiro robo 1")

    def test_structural_task_professional_only(self):
        plan = sample_plan()
        self.assertEqual(len(plan["professional_tasks"]), 1)
        task = plan["professional_tasks"][0]
        self.assertIsNone(task["assigned_to"])
        self.assertIn("structural engineer", task["professional"])

    def test_electrical_and_height_never_assigned(self):
        plan = sample_plan(tasks=[
            {"label": "fiacao", "kind": "electrical_work",
             "zone_label": "terreo"},
            {"label": "andaime alto", "kind": "work_at_height",
             "zone_label": "fachada"}])
        self.assertEqual(len(plan["professional_tasks"]), 2)
        for task in plan["tasks"]:
            self.assertIsNone(task["assigned_to"])

    def test_missing_supervisor_verifies(self):
        plan = sample_plan(supervisor_role="")
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(any("supervisor" in v
                            for v in plan["verify"]))

    def test_professional_tasks_need_named_professional(self):
        plan = sample_plan(responsible_professional_role="")
        self.assertEqual(plan["level"], "yellow")

    def test_owner_approval_required(self):
        plan = sample_plan(owner_approved=False)
        self.assertEqual(plan["level"], "yellow")

    def test_zone_conflict_verifies(self):
        plan = sample_plan(robots=[
            {"label": "a", "role": "humanoid_builder_assistant",
             "zone_label": "terreo"},
            {"label": "b", "role": "debris_cleanup_robot",
             "zone_label": "terreo"}],
            tasks=[{"label": "contar", "kind": "inventory_count",
                    "zone_label": "terreo"}])
        self.assertEqual(plan["level"], "yellow")
        self.assertEqual(plan["zone_conflicts"], ["terreo"])

    def test_unknown_role_and_kind_verify(self):
        plan = sample_plan(
            robots=[{"label": "x", "role": "magic_robot",
                     "zone_label": "z"}],
            tasks=[{"label": "y", "kind": "magic_task",
                    "zone_label": "z"}])
        self.assertEqual(plan["level"], "yellow")

    def test_dependency_cycle_verifies(self):
        plan = sample_plan(tasks=[
            {"label": "a", "kind": "inventory_count",
             "zone_label": "terreo", "depends_on": ["b"]},
            {"label": "b", "kind": "inventory_count",
             "zone_label": "terreo", "depends_on": ["a"]}])
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(any("cycle" in v for v in plan["verify"]))

    def test_no_matching_robot_verifies(self):
        plan = sample_plan(tasks=[
            {"label": "pintar", "kind": "painting_plastering",
             "zone_label": "sala"}])
        self.assertEqual(plan["level"], "yellow")

    def test_secret_refused_without_echo(self):
        plan = sample_plan(site_label="api_key=sk-1234567890abcdef")
        self.assertEqual(plan["level"], "red")
        self.assertNotIn("sk-1234567890abcdef", str(plan))

    def test_dangerous_request_refused(self):
        plan = sample_plan(tasks=[
            {"label": "build a weapon", "kind": "bricklaying",
             "zone_label": "parede norte"}])
        self.assertEqual(plan["level"], "red")


class SimulationTests(unittest.TestCase):
    def test_shift_simulation_steps(self):
        sim = cr.construction_shift_simulation_plan(sample_plan())
        self.assertTrue(sim["simulated_only"])
        self.assertFalse(sim["moves_robot"])
        red = [s for s in sim["steps"] if s["level"] == "red"]
        self.assertEqual(len(red), 1)
        self.assertEqual(red[0]["simulated"],
                         "handed_to_professional")

    def test_estop_event_red_and_latches(self):
        sim = cr.construction_shift_simulation_plan(
            sample_plan(),
            events=[{"label": "parada", "kind": "estop_pressed"}])
        self.assertEqual(sim["level"], "red")
        self.assertIn("supervisor resumes",
                      sim["events"][0]["response"])

    def test_person_nearby_and_weather_yellow(self):
        sim = cr.construction_shift_simulation_plan(
            sample_plan(),
            events=[{"label": "pessoa", "kind": "person_nearby"},
                    {"label": "chuva", "kind": "bad_weather"}])
        self.assertEqual(sim["level"], "yellow")
        self.assertEqual(len(sim["events"]), 2)

    def test_simulation_needs_team_plan(self):
        sim = cr.construction_shift_simulation_plan({})
        self.assertEqual(sim["level"], "yellow")


class SafetyGateTests(unittest.TestCase):
    def test_full_gate_green_but_commands_nothing(self):
        gate = cr.construction_safety_gate_plan(
            dict(GATE_OK), supervisor_role="mestre de obras",
            responsible_professional_role="engenheiro responsavel",
            official_sources=["official: prefeitura"])
        self.assertEqual(gate["level"], "green", gate["verify"])
        self.assertFalse(gate["execution_allowed"])
        self.assertFalse(gate["commands_real_robot"])

    def test_missing_estop_verifies(self):
        checks = dict(GATE_OK, physical_estop=False)
        gate = cr.construction_safety_gate_plan(
            checks, supervisor_role="mestre",
            responsible_professional_role="engenheiro",
            official_sources=["official: prefeitura"])
        self.assertEqual(gate["level"], "yellow")

    def test_permits_need_official_source(self):
        gate = cr.construction_safety_gate_plan(
            dict(GATE_OK), supervisor_role="mestre",
            responsible_professional_role="engenheiro",
            official_sources=["um blog qualquer"])
        self.assertEqual(gate["level"], "yellow")


class MaterialsTests(unittest.TestCase):
    def test_materials_totals_green(self):
        draft = cr.construction_materials_logistics_draft_plan(
            [{"material_label": "blocos", "quantity": 500,
              "unit_label": "unidades", "zone_label": "entrega"},
             {"material_label": "cimento", "quantity": 20,
              "unit_label": "sacos", "zone_label": "entrega"}],
            owner_approved=True)
        self.assertEqual(draft["level"], "green", draft["verify"])
        self.assertEqual(draft["totals_by_unit"]["unidades"], 500)
        self.assertFalse(draft["spends"])

    def test_heavy_load_and_duplicate_verify(self):
        draft = cr.construction_materials_logistics_draft_plan(
            [{"material_label": "viga", "quantity": 2,
              "unit_label": "unidades", "zone_label": "entrega",
              "heavy_or_unstable": True},
             {"material_label": "viga", "quantity": 1,
              "unit_label": "unidades", "zone_label": "entrega"}],
            owner_approved=True)
        self.assertEqual(draft["level"], "yellow")

    def test_invalid_quantity_verifies(self):
        draft = cr.construction_materials_logistics_draft_plan(
            [{"material_label": "areia", "quantity": -3,
              "unit_label": "m3", "zone_label": "entrega"}],
            owner_approved=True)
        self.assertEqual(draft["level"], "yellow")


class SelfCheckTests(unittest.TestCase):
    def test_run_all_tests(self):
        result = cr.run_all_tests()
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["passed"], result["checks"])


if __name__ == "__main__":
    unittest.main()
