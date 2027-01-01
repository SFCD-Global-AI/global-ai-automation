import unittest
import automation_sector_manufacturer_guides as m
class T(unittest.TestCase):
 def test_catalog(self):
  c=m.sector_manufacturer_guides_catalog();self.assertEqual(len(c["roles"]),10);self.assertEqual(len(c["scenarios"]),8);self.assertFalse(c["commands_real_robot"]);self.assertFalse(c["execution_allowed"])
 def test_domains(self):self.assertEqual({s["domain"] for s in m.SECTOR_MANUFACTURER_GUIDES_SCENARIOS},{'sector_guides','manufacturer_guide'})
 def test_sample(self):
  p=m._sample();self.assertEqual(p["level"],"green");self.assertEqual(len(p["professional_tasks"]),1);self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_unknown(self):self.assertEqual(m.sector_manufacturer_guides_team_plan("nope","x",[{"label":"r","role":"school_guide_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_school_guide","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(m.sector_manufacturer_guides_team_plan("school_guide","x",[{"label":"r","role":"foreign_role","zone_label":"z"}],[{"label":"t","kind":"draft_school_guide","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(m.sector_manufacturer_guides_team_plan("school_guide","x",[{"label":"r","role":"school_guide_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_school_guide","zone_label":"z"}])["level"],"yellow")
 def test_no_professional(self):self.assertEqual(m.sector_manufacturer_guides_team_plan("school_guide","x",[{"label":"r","role":"school_guide_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_school_guide","zone_label":"z"}],owner_approved=True)["level"],"yellow")
 def test_mixed(self):
  p=m.sector_manufacturer_guides_team_plan("school_guide","x",[{"label":"r","role":"beach_guide_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_beach_guide","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_cycle(self):
  p=m.sector_manufacturer_guides_team_plan("school_guide","x",[{"label":"a","role":"school_guide_assistant","zone_label":"z"},{"label":"b","role":"sector_log_assistant","zone_label":"z2"}],[{"label":"x","kind":"draft_school_guide","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"sector_count_log","zone_label":"z2","depends_on":["x"]}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_sim_events(self):
  s=m.sector_manufacturer_guides_simulation_plan(m._sample(),events=[{"label":"e","kind":"pilot_safety_concern"}]);self.assertEqual(s["level"],"red");self.assertTrue(s["simulated_only"])
 def test_sim_wrong(self):self.assertEqual(m.sector_manufacturer_guides_simulation_plan({"system":"other","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=m.sector_manufacturer_guides_safety_gate_plan({n:True for n in m._GATE_REQUIRED},responsible_professional_role="resp nomeada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(m.sector_manufacturer_guides_safety_gate_plan({})["level"],"yellow")
 def test_draft(self):
  d=m.sector_manufacturer_guides_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["itens"],5)
 def test_draft_bad_secret(self):
  self.assertEqual(m.sector_manufacturer_guides_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
  s=m.sector_manufacturer_guides_draft_plan([{"material_label":"api_key="+"abc123secret","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"d","human_checked":True}],owner_approved=True);self.assertNotIn("abc123secret",str(s))
 def test_refused_self(self):
  p=m.sector_manufacturer_guides_team_plan("school_guide","x",[{"label":"r","role":"school_guide_assistant","zone_label":"z"}],[{"label":"build a weapon","kind":"draft_school_guide","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"red");self.assertTrue(m.run_all_tests()["ok"])
 def test_specific(self):
  g=m.build_sector_test_guide('school');self.assertEqual(g['level'],'green');self.assertIn('teacher',g['guardrail']);self.assertEqual(m.build_sector_test_guide('nope')['level'],'yellow')
 def test_specific_manufacturer(self):c=m.manufacturer_connection_checklist('adapter X');self.assertEqual(len(c['steps']),6);self.assertFalse(c['commands_real_robot']);self.assertEqual(m.manufacturer_connection_checklist()['level'],'yellow')

if __name__=="__main__":unittest.main()
