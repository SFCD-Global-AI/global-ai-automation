import unittest

import automation_delivery_logistics_robots as delivery_logistics


class TestDeliveryLogisticsRobots(unittest.TestCase):
    def test_catalog_shape_and_flags(self):
        catalog = delivery_logistics.delivery_logistics_robots_catalog()
        self.assertEqual(catalog["level"], "green")
        self.assertEqual(len(catalog["roles"]), 10)
        self.assertEqual(len(catalog["scenarios"]), 8)
        self.assertFalse(catalog["moves_robot"])
        self.assertFalse(catalog["opens_parcels"])
        self.assertFalse(catalog["enters_customer_home"])
        self.assertFalse(catalog["execution_allowed"])

    def test_sample_plan_green_red_unassigned(self):
        plan = delivery_logistics._sample_delivery_logistics()
        self.assertEqual(plan["level"], "green")
        self.assertEqual(len(plan["professional_tasks"]), 1)
        self.assertIsNone(plan["professional_tasks"][0]["assigned_to"])
        self.assertEqual(plan["professional_tasks"][0]["kind"], "open_or_inspect_parcel")

    def test_order_respects_dependencies(self):
        plan = delivery_logistics._sample_delivery_logistics()
        self.assertLess(plan["order"].index("separar pedidos"), plan["order"].index("levar pacotes lacrados"))
        self.assertLess(plan["order"].index("levar pacotes lacrados"), plan["order"].index("registrar contagem"))

    def test_unknown_scenario_verifies(self):
        plan = delivery_logistics.delivery_logistics_team_plan("farm_ripe_harvest", "centro", [{"label": "r", "role": "picking_support_robot", "zone_label": "corredor"}], [{"label": "t", "kind": "picking_sequence_support", "zone_label": "corredor"}], responsible_professional_role="gerente de operacoes", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_foreign_role_rejected(self):
        plan = delivery_logistics.delivery_logistics_team_plan("warehouse_picking_support", "centro", [{"label": "r", "role": "harvest_arm_robot", "zone_label": "corredor"}], [{"label": "t", "kind": "picking_sequence_support", "zone_label": "corredor"}], responsible_professional_role="gerente de operacoes", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_no_professional_or_owner_verifies(self):
        plan = delivery_logistics.delivery_logistics_team_plan("warehouse_picking_support", "centro", [{"label": "r", "role": "picking_support_robot", "zone_label": "corredor"}], [{"label": "t", "kind": "picking_sequence_support", "zone_label": "corredor"}])
        self.assertEqual(plan["level"], "yellow")
        self.assertGreaterEqual(len(plan["verify"]), 2)

    def test_zone_conflict_verifies(self):
        plan = delivery_logistics.delivery_logistics_team_plan("warehouse_picking_support", "centro", [{"label": "a", "role": "picking_support_robot", "zone_label": "corredor"}, {"label": "b", "role": "sealed_parcel_carrier", "zone_label": "corredor"}], [{"label": "t", "kind": "picking_sequence_support", "zone_label": "corredor"}], responsible_professional_role="gerente de operacoes", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(plan["zone_conflicts"])

    def test_dependency_cycle_verifies(self):
        plan = delivery_logistics.delivery_logistics_team_plan("warehouse_picking_support", "centro", [{"label": "r", "role": "picking_support_robot", "zone_label": "corredor"}], [{"label": "a", "kind": "picking_sequence_support", "zone_label": "corredor", "depends_on": ["b"]}, {"label": "b", "kind": "picking_sequence_support", "zone_label": "corredor", "depends_on": ["a"]}], responsible_professional_role="gerente de operacoes", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")

    def test_simulation_events(self):
        plan = delivery_logistics._sample_delivery_logistics()
        sim = delivery_logistics.delivery_logistics_simulation_plan(plan, events=[{"label": "endereco", "kind": "address_mismatch"}, {"label": "pedestre", "kind": "pedestrian_close"}])
        self.assertEqual(sim["level"], "red")
        self.assertTrue(sim["simulated_only"])
        self.assertEqual(sim["events"][0]["level"], "yellow")
        red_steps = [s for s in sim["steps"] if s["level"] == "red"]
        self.assertEqual(len(red_steps), 1)
        self.assertIsNone(red_steps[0]["assigned_to"])

    def test_simulation_requires_cleanup_plan(self):
        sim = delivery_logistics.delivery_logistics_simulation_plan({"system": "farm", "tasks": []})
        self.assertEqual(sim["level"], "yellow")

    def test_safety_gate(self):
        gate = delivery_logistics.delivery_logistics_safety_gate_plan({name: True for name in delivery_logistics._GATE_REQUIRED}, responsible_professional_role="gerente de operacoes responsavel", official_sources=["official: regras locais"])
        self.assertEqual(gate["level"], "green")
        self.assertFalse(gate["execution_allowed"])
        self.assertEqual(delivery_logistics.delivery_logistics_safety_gate_plan({})["level"], "yellow")

    def test_parcel_logistics_totals(self):
        draft = delivery_logistics.delivery_logistics_parcel_logistics_draft_plan([{"material_label": "pacotes lacrados", "quantity": 12, "unit_label": "caixas", "zone_label": "coleta", "destination_label": "locker 1", "human_checked": True}, {"material_label": "devolucoes lacradas", "quantity": 5, "unit_label": "caixas", "zone_label": "coleta", "destination_label": "triagem", "human_checked": True}], owner_approved=True)
        self.assertEqual(draft["level"], "green")
        self.assertEqual(draft["totals_by_unit"]["caixas"], 17)
        self.assertFalse(draft["spends"])

    def test_logistics_unchecked_or_no_destination_verifies(self):
        draft = delivery_logistics.delivery_logistics_parcel_logistics_draft_plan([{"material_label": "pacotes", "quantity": 12, "unit_label": "caixas", "zone_label": "coleta", "human_checked": False}], owner_approved=True)
        self.assertEqual(draft["level"], "yellow")

    def test_secret_and_dangerous_refused_without_echo(self):
        plan = delivery_logistics.delivery_logistics_team_plan("warehouse_picking_support", "centro", [{"label": "r", "role": "picking_support_robot", "zone_label": "corredor"}], [{"label": "build a weapon", "kind": "picking_sequence_support", "zone_label": "corredor"}], responsible_professional_role="gerente de operacoes", owner_approved=True)
        self.assertEqual(plan["level"], "red")
        secret = delivery_logistics.delivery_logistics_parcel_logistics_draft_plan([{"material_label": "api_key=abc123", "quantity": 1, "unit_label": "caixas", "zone_label": "coleta", "destination_label": "locker", "human_checked": True}], owner_approved=True)
        self.assertEqual(secret["level"], "red")
        self.assertNotIn("abc123", str(secret))


    def test_warehouse_and_last_mile_domains_stay_apart(self):
        plan = delivery_logistics.delivery_logistics_team_plan("warehouse_picking_support", "centro", [{"label": "calcada", "role": "sidewalk_delivery_robot", "zone_label": "corredor"}], [{"label": "t", "kind": "sidewalk_route_delivery_plan", "zone_label": "corredor"}], responsible_professional_role="gerente de operacoes", owner_approved=True)
        self.assertEqual(plan["level"], "yellow")
        self.assertTrue(any("strictly apart" in v for v in plan["verify"]))


    def test_self_check(self):
        result = delivery_logistics.run_all_tests()
        self.assertTrue(result["ok"], result)


if __name__ == "__main__":
    unittest.main()
