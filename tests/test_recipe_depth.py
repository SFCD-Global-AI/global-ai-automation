import unittest
import automation_recipe_depth as m
class T(unittest.TestCase):
 def test_catalog(self):
  c=m.recipe_depth_catalog();self.assertEqual(len(c["roles"]),10);self.assertEqual(len(c["scenarios"]),8);self.assertFalse(c["commands_real_robot"]);self.assertFalse(c["execution_allowed"])
 def test_domains(self):self.assertEqual({s["domain"] for s in m.RECIPE_DEPTH_SCENARIOS},{'depth_audit','deepening_draft'})
 def test_sample(self):
  p=m._sample();self.assertEqual(p["level"],"green");self.assertEqual(len(p["professional_tasks"]),1);self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_unknown(self):self.assertEqual(m.recipe_depth_team_plan("nope","x",[{"label":"r","role":"field_completeness_assistant","zone_label":"z"}],[{"label":"t","kind":"audit_field_completeness","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(m.recipe_depth_team_plan("field_completeness","x",[{"label":"r","role":"foreign_role","zone_label":"z"}],[{"label":"t","kind":"audit_field_completeness","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(m.recipe_depth_team_plan("field_completeness","x",[{"label":"r","role":"field_completeness_assistant","zone_label":"z"}],[{"label":"t","kind":"audit_field_completeness","zone_label":"z"}])["level"],"yellow")
 def test_no_professional(self):self.assertEqual(m.recipe_depth_team_plan("field_completeness","x",[{"label":"r","role":"field_completeness_assistant","zone_label":"z"}],[{"label":"t","kind":"audit_field_completeness","zone_label":"z"}],owner_approved=True)["level"],"yellow")
 def test_mixed(self):
  p=m.recipe_depth_team_plan("field_completeness","x",[{"label":"r","role":"deepen_steps_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_deeper_steps","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_cycle(self):
  p=m.recipe_depth_team_plan("field_completeness","x",[{"label":"a","role":"field_completeness_assistant","zone_label":"z"},{"label":"b","role":"recipe_log_assistant","zone_label":"z2"}],[{"label":"x","kind":"audit_field_completeness","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"recipe_count_log","zone_label":"z2","depends_on":["x"]}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_sim_events(self):
  s=m.recipe_depth_simulation_plan(m._sample(),events=[{"label":"e","kind":"dangerous_step_found"}]);self.assertEqual(s["level"],"red");self.assertTrue(s["simulated_only"])
 def test_sim_wrong(self):self.assertEqual(m.recipe_depth_simulation_plan({"system":"other","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=m.recipe_depth_safety_gate_plan({n:True for n in m._GATE_REQUIRED},responsible_professional_role="resp nomeada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(m.recipe_depth_safety_gate_plan({})["level"],"yellow")
 def test_draft(self):
  d=m.recipe_depth_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["itens"],5)
 def test_draft_bad_secret(self):
  self.assertEqual(m.recipe_depth_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
  s=m.recipe_depth_draft_plan([{"material_label":"api_key="+"abc123secret","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"d","human_checked":True}],owner_approved=True);self.assertNotIn("abc123secret",str(s))
 def test_refused_self(self):
  p=m.recipe_depth_team_plan("field_completeness","x",[{"label":"r","role":"field_completeness_assistant","zone_label":"z"}],[{"label":"build a weapon","kind":"audit_field_completeness","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"red");self.assertTrue(m.run_all_tests()["ok"])
 def test_specific(self):
  a=m.audit_recipe_depth([{'title':'a','steps':1,'safety':1}]);self.assertEqual(a['recipes'][0]['depth_score'],3);self.assertIn('tests',a['recipes'][0]['missing'])
 def test_specific_deepen(self):d=m.deepen_recipe_draft('a',['tests','bogus']);self.assertEqual(len(d['draft_tasks']),1);self.assertFalse(d['auto_publishes'])

if __name__=="__main__":unittest.main()
