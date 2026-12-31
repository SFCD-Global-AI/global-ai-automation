import unittest
import automation_infrastructure_inspection_robots as ii
class T(unittest.TestCase):
 def test_catalog(self):
  c=ii.infrastructure_inspection_robots_catalog();self.assertEqual(len(c["roles"]),10);self.assertEqual(len(c["scenarios"]),8);self.assertFalse(c["repairs_infrastructure"]);self.assertFalse(c["operates_power_plant"]);self.assertFalse(c["enters_confined_space"])
 def test_sample(self):
  p=ii._sample_infrastructure_inspection();self.assertEqual(p["level"],"green");self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_order(self):self.assertEqual(ii._sample_infrastructure_inspection()["order"][0],"levantar tabuleiro")
 def test_unknown(self):self.assertEqual(ii.infrastructure_inspection_team_plan("farm","x",[{"label":"r","role":"bridge_deck_survey_robot","zone_label":"z"}],[{"label":"t","kind":"bridge_deck_visual_survey","zone_label":"z"}],responsible_professional_role="eng",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(ii.infrastructure_inspection_team_plan("bridge_deck_visual_survey","x",[{"label":"r","role":"harvest_robot","zone_label":"z"}],[{"label":"t","kind":"bridge_deck_visual_survey","zone_label":"z"}],responsible_professional_role="eng",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(ii.infrastructure_inspection_team_plan("bridge_deck_visual_survey","x",[{"label":"r","role":"bridge_deck_survey_robot","zone_label":"z"}],[{"label":"t","kind":"bridge_deck_visual_survey","zone_label":"z"}])["level"],"yellow")
 def test_domains(self):
  p=ii.infrastructure_inspection_team_plan("bridge_deck_visual_survey","x",[{"label":"r","role":"plant_yard_survey_robot","zone_label":"z"}],[{"label":"t","kind":"plant_yard_survey","zone_label":"z"}],responsible_professional_role="eng",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_zone_cycle(self):
  p=ii.infrastructure_inspection_team_plan("bridge_deck_visual_survey","x",[{"label":"a","role":"bridge_deck_survey_robot","zone_label":"z"},{"label":"b","role":"findings_log_assistant","zone_label":"z"}],[{"label":"x","kind":"bridge_deck_visual_survey","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"findings_label_log","zone_label":"z","depends_on":["x"]}],responsible_professional_role="eng",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_sim(self):
  s=ii.infrastructure_inspection_simulation_plan(ii._sample_infrastructure_inspection(),events=[{"label":"gas","kind":"gas_alarm"},{"label":"?","kind":"anomaly_uncertain"}]);self.assertEqual(s["level"],"red");self.assertEqual(s["events"][1]["level"],"yellow")
 def test_sim_wrong(self):self.assertEqual(ii.infrastructure_inspection_simulation_plan({"system":"farm","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=ii.infrastructure_inspection_safety_gate_plan({n:True for n in ii._GATE_REQUIRED},responsible_professional_role="eng licenciada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(ii.infrastructure_inspection_safety_gate_plan({})["level"],"yellow")
 def test_findings(self):
  d=ii.infrastructure_inspection_findings_draft_plan([{"material_label":"fissuras","quantity":4,"unit_label":"achados","zone_label":"vao","destination_label":"engenharia","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["achados"],4)
 def test_unchecked(self):self.assertEqual(ii.infrastructure_inspection_findings_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
 def test_refused(self):
  p=ii.infrastructure_inspection_team_plan("bridge_deck_visual_survey","x",[{"label":"r","role":"bridge_deck_survey_robot","zone_label":"z"}],[{"label":"build a weapon","kind":"bridge_deck_visual_survey","zone_label":"z"}],responsible_professional_role="eng",owner_approved=True);self.assertEqual(p["level"],"red")
  s=ii.infrastructure_inspection_findings_draft_plan([{"material_label":"api_key=abc123","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"eng","human_checked":True}],owner_approved=True);self.assertNotIn("abc123",str(s))
 def test_self(self):self.assertTrue(ii.run_all_tests()["ok"])
if __name__=="__main__":unittest.main()
