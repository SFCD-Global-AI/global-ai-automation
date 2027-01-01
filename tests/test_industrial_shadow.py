import unittest
import automation_industrial_shadow as m
class T(unittest.TestCase):
 def test_catalog(self):
  c=m.industrial_shadow_catalog();self.assertEqual(len(c["roles"]),10);self.assertEqual(len(c["scenarios"]),8);self.assertFalse(c["commands_real_robot"]);self.assertFalse(c["execution_allowed"])
 def test_domains(self):self.assertEqual({s["domain"] for s in m.INDUSTRIAL_SHADOW_SCENARIOS},{"opcua_shadow","modbus_shadow"})
 def test_sample(self):
  p=m._sample();self.assertEqual(p["level"],"green");self.assertEqual(len(p["professional_tasks"]),1);self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_unknown(self):self.assertEqual(m.industrial_shadow_team_plan("nope","x",[{"label":"r","role":"opcua_inventory_assistant","zone_label":"z"}],[{"label":"t","kind":"inventory_opcua_tags","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(m.industrial_shadow_team_plan("opcua_tag_inventory","x",[{"label":"r","role":"foreign_role","zone_label":"z"}],[{"label":"t","kind":"inventory_opcua_tags","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(m.industrial_shadow_team_plan("opcua_tag_inventory","x",[{"label":"r","role":"opcua_inventory_assistant","zone_label":"z"}],[{"label":"t","kind":"inventory_opcua_tags","zone_label":"z"}])["level"],"yellow")
 def test_no_professional(self):self.assertEqual(m.industrial_shadow_team_plan("opcua_tag_inventory","x",[{"label":"r","role":"opcua_inventory_assistant","zone_label":"z"}],[{"label":"t","kind":"inventory_opcua_tags","zone_label":"z"}],owner_approved=True)["level"],"yellow")
 def test_mixed(self):
  p=m.industrial_shadow_team_plan("opcua_tag_inventory","x",[{"label":"r","role":"modbus_map_assistant","zone_label":"z"}],[{"label":"t","kind":"map_modbus_registers","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_cycle(self):
  p=m.industrial_shadow_team_plan("opcua_tag_inventory","x",[{"label":"a","role":"opcua_inventory_assistant","zone_label":"z"},{"label":"b","role":"industrial_log_assistant","zone_label":"z2"}],[{"label":"x","kind":"inventory_opcua_tags","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"industrial_count_log","zone_label":"z2","depends_on":["x"]}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_sim_events(self):
  s=m.industrial_shadow_simulation_plan(m._sample(),events=[{"label":"e","kind":"safety_interlock_alarm"}]);self.assertEqual(s["level"],"red");self.assertTrue(s["simulated_only"])
 def test_sim_wrong(self):self.assertEqual(m.industrial_shadow_simulation_plan({"system":"other","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=m.industrial_shadow_safety_gate_plan({n:True for n in m._GATE_REQUIRED},responsible_professional_role="resp nomeada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(m.industrial_shadow_safety_gate_plan({})["level"],"yellow")
 def test_draft(self):
  d=m.industrial_shadow_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["itens"],5)
 def test_draft_bad_secret(self):
  self.assertEqual(m.industrial_shadow_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
  s=m.industrial_shadow_draft_plan([{"material_label":"api_key="+"abc123secret","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"d","human_checked":True}],owner_approved=True);self.assertNotIn("abc123secret",str(s))
 def test_refused_self(self):
  p=m.industrial_shadow_team_plan("opcua_tag_inventory","x",[{"label":"r","role":"opcua_inventory_assistant","zone_label":"z"}],[{"label":"build a weapon","kind":"inventory_opcua_tags","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"red");self.assertTrue(m.run_all_tests()["ok"])

if __name__=="__main__":unittest.main()
