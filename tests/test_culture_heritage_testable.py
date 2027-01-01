import unittest
import automation_culture_heritage_testable as m
class T(unittest.TestCase):
 def test_catalog(self):
  c=m.culture_heritage_testable_catalog();self.assertEqual(len(c["roles"]),10);self.assertEqual(len(c["scenarios"]),8);self.assertFalse(c["commands_real_robot"]);self.assertFalse(c["execution_allowed"])
 def test_domains(self):self.assertEqual({s["domain"] for s in m.CULTURE_HERITAGE_TESTABLE_SCENARIOS},{'culture_access','heritage_records'})
 def test_sample(self):
  p=m._sample();self.assertEqual(p["level"],"green");self.assertEqual(len(p["professional_tasks"]),1);self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_unknown(self):self.assertEqual(m.culture_heritage_testable_team_plan("nope","x",[{"label":"r","role":"exhibition_guide_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_exhibition_guide","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(m.culture_heritage_testable_team_plan("exhibition_guide","x",[{"label":"r","role":"foreign_role","zone_label":"z"}],[{"label":"t","kind":"draft_exhibition_guide","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(m.culture_heritage_testable_team_plan("exhibition_guide","x",[{"label":"r","role":"exhibition_guide_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_exhibition_guide","zone_label":"z"}])["level"],"yellow")
 def test_no_professional(self):self.assertEqual(m.culture_heritage_testable_team_plan("exhibition_guide","x",[{"label":"r","role":"exhibition_guide_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_exhibition_guide","zone_label":"z"}],owner_approved=True)["level"],"yellow")
 def test_mixed(self):
  p=m.culture_heritage_testable_team_plan("exhibition_guide","x",[{"label":"r","role":"artifact_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"record_artifact_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_cycle(self):
  p=m.culture_heritage_testable_team_plan("exhibition_guide","x",[{"label":"a","role":"exhibition_guide_assistant","zone_label":"z"},{"label":"b","role":"culture_log_assistant","zone_label":"z2"}],[{"label":"x","kind":"draft_exhibition_guide","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"culture_count_log","zone_label":"z2","depends_on":["x"]}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_sim_events(self):
  s=m.culture_heritage_testable_simulation_plan(m._sample(),events=[{"label":"e","kind":"artifact_damaged"}]);self.assertEqual(s["level"],"red");self.assertTrue(s["simulated_only"])
 def test_sim_wrong(self):self.assertEqual(m.culture_heritage_testable_simulation_plan({"system":"other","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=m.culture_heritage_testable_safety_gate_plan({n:True for n in m._GATE_REQUIRED},responsible_professional_role="resp nomeada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(m.culture_heritage_testable_safety_gate_plan({})["level"],"yellow")
 def test_draft(self):
  d=m.culture_heritage_testable_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["itens"],5)
 def test_draft_bad_secret(self):
  self.assertEqual(m.culture_heritage_testable_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
  s=m.culture_heritage_testable_draft_plan([{"material_label":"api_key="+"abc123secret","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"d","human_checked":True}],owner_approved=True);self.assertNotIn("abc123secret",str(s))
 def test_refused_self(self):
  p=m.culture_heritage_testable_team_plan("exhibition_guide","x",[{"label":"r","role":"exhibition_guide_assistant","zone_label":"z"}],[{"label":"build a weapon","kind":"draft_exhibition_guide","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"red");self.assertTrue(m.run_all_tests()["ok"])
 def test_specific(self):
  p=m.build_culture_heritage_testable([{'title':'accessible route'}]);self.assertEqual(p['level'],'green');self.assertFalse(p['auto_publishes']);self.assertIn('approval_stop',p['recipes'][0])
 def test_specific_more(self):
  p=m.build_culture_heritage_testable([{'title':'x'}]);v=m.validate_culture_heritage_testable(p);self.assertTrue(v['complete']);self.assertFalse(v['certifies']);self.assertEqual(m.validate_culture_heritage_testable({})['level'],'yellow')

if __name__=="__main__":unittest.main()
