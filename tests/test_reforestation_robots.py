import unittest
import automation_reforestation_robots as m
class T(unittest.TestCase):
 def test_catalog(self):
  c=m.reforestation_catalog();self.assertEqual(len(c["roles"]),10);self.assertEqual(len(c["scenarios"]),8);self.assertFalse(c["commands_real_robot"]);self.assertFalse(c["execution_allowed"])
 def test_sample(self):
  p=m._sample();self.assertEqual(p["level"],"green");self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_order(self):self.assertEqual(m._sample()["order"][0],"plantar mudas")
 def test_unknown(self):self.assertEqual(m.reforestation_team_plan("nope","x",[{"label":"r","role":"seedling_planter_robot","zone_label":"z"}],[{"label":"t","kind":"plant_seedlings","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(m.reforestation_team_plan("native_seedling_planting","x",[{"label":"r","role":"foreign_role","zone_label":"z"}],[{"label":"t","kind":"plant_seedlings","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(m.reforestation_team_plan("native_seedling_planting","x",[{"label":"r","role":"seedling_planter_robot","zone_label":"z"}],[{"label":"t","kind":"plant_seedlings","zone_label":"z"}])["level"],"yellow")
 def test_no_professional(self):self.assertEqual(m.reforestation_team_plan("native_seedling_planting","x",[{"label":"r","role":"seedling_planter_robot","zone_label":"z"}],[{"label":"t","kind":"plant_seedlings","zone_label":"z"}],owner_approved=True)["level"],"yellow")
 def test_domains(self):
  p=m.reforestation_team_plan("native_seedling_planting","x",[{"label":"r","role":"survival_survey_robot","zone_label":"z"}],[{"label":"t","kind":"survey_survival","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_zone_cycle(self):
  p=m.reforestation_team_plan("native_seedling_planting","x",[{"label":"a","role":"seedling_planter_robot","zone_label":"z"},{"label":"b","role":"planting_log_assistant","zone_label":"z"}],[{"label":"x","kind":"plant_seedlings","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"planting_count_log","zone_label":"z","depends_on":["x"]}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_sim(self):
  s=m.reforestation_simulation_plan(m._sample(),events=[{"label":"e","kind":"fire_or_smoke"},{"label":"?","kind":"invasive_species_suspected"}]);self.assertEqual(s["level"],"red");self.assertEqual(s["events"][1]["level"],"yellow")
 def test_sim_wrong(self):self.assertEqual(m.reforestation_simulation_plan({"system":"other","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=m.reforestation_safety_gate_plan({n:True for n in m._GATE_REQUIRED},responsible_professional_role="resp nomeada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(m.reforestation_safety_gate_plan({})["level"],"yellow")
 def test_draft(self):
  d=m.reforestation_draft_plan([{"material_label":"mudas nativas rotuladas","quantity":120,"unit_label":"mudas","zone_label":"talhao 1","destination_label":"plantio aprovado","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["mudas"],120)
 def test_unchecked_and_secret(self):
  self.assertEqual(m.reforestation_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
  s=m.reforestation_draft_plan([{"material_label":"api_key="+"abc123secret","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"d","human_checked":True}],owner_approved=True);self.assertNotIn("abc123secret",str(s))
 def test_refused_and_self(self):
  p=m.reforestation_team_plan("native_seedling_planting","x",[{"label":"r","role":"seedling_planter_robot","zone_label":"z"}],[{"label":"build a weapon","kind":"plant_seedlings","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"red");self.assertTrue(m.run_all_tests()["ok"])
if __name__=="__main__":unittest.main()
