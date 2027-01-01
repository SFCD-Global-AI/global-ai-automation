import unittest
import automation_condominiums_street_markets as m
class T(unittest.TestCase):
 def test_catalog(self):
  c=m.condominiums_street_markets_catalog();self.assertEqual(len(c["roles"]),10);self.assertEqual(len(c["scenarios"]),8);self.assertFalse(c["commands_real_robot"]);self.assertFalse(c["execution_allowed"])
 def test_domains(self):self.assertEqual({s["domain"] for s in m.CONDOMINIUMS_STREET_MARKETS_SCENARIOS},{'condo_service','market_admin'})
 def test_sample(self):
  p=m._sample();self.assertEqual(p["level"],"green");self.assertEqual(len(p["professional_tasks"]),1);self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_unknown(self):self.assertEqual(m.condominiums_street_markets_team_plan("nope","x",[{"label":"r","role":"common_area_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_common_areas","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(m.condominiums_street_markets_team_plan("common_area_labels","x",[{"label":"r","role":"foreign_role","zone_label":"z"}],[{"label":"t","kind":"label_common_areas","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(m.condominiums_street_markets_team_plan("common_area_labels","x",[{"label":"r","role":"common_area_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_common_areas","zone_label":"z"}])["level"],"yellow")
 def test_no_professional(self):self.assertEqual(m.condominiums_street_markets_team_plan("common_area_labels","x",[{"label":"r","role":"common_area_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_common_areas","zone_label":"z"}],owner_approved=True)["level"],"yellow")
 def test_mixed(self):
  p=m.condominiums_street_markets_team_plan("common_area_labels","x",[{"label":"r","role":"stall_layout_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_stall_layout","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_cycle(self):
  p=m.condominiums_street_markets_team_plan("common_area_labels","x",[{"label":"a","role":"common_area_labels_assistant","zone_label":"z"},{"label":"b","role":"condominiums_street_markets_log_assistant","zone_label":"z2"}],[{"label":"x","kind":"label_common_areas","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"condominiums_street_markets_count_log","zone_label":"z2","depends_on":["x"]}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_sim_events(self):
  s=m.condominiums_street_markets_simulation_plan(m._sample(),events=[{"label":"e","kind":"utility_fault_reported"}]);self.assertEqual(s["level"],"red");self.assertTrue(s["simulated_only"])
 def test_sim_wrong(self):self.assertEqual(m.condominiums_street_markets_simulation_plan({"system":"other","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=m.condominiums_street_markets_safety_gate_plan({n:True for n in m._GATE_REQUIRED},responsible_professional_role="resp nomeada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(m.condominiums_street_markets_safety_gate_plan({})["level"],"yellow")
 def test_draft(self):
  d=m.condominiums_street_markets_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["itens"],5)
 def test_draft_bad_secret(self):
  self.assertEqual(m.condominiums_street_markets_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
  s=m.condominiums_street_markets_draft_plan([{"material_label":"api_key="+"abc123secret","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"d","human_checked":True}],owner_approved=True);self.assertNotIn("abc123secret",str(s))
 def test_refused_self(self):
  p=m.condominiums_street_markets_team_plan("common_area_labels","x",[{"label":"r","role":"common_area_labels_assistant","zone_label":"z"}],[{"label":"build a weapon","kind":"label_common_areas","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"red");self.assertTrue(m.run_all_tests()["ok"])
 def test_specific(self):
  p=m.build_condominiums_street_markets([{'title':'sample plan'}]);self.assertEqual(p['level'],'green');self.assertFalse(p['auto_publishes']);self.assertIn('approval_stop',p['recipes'][0])
 def test_specific_more(self):
  p=m.build_condominiums_street_markets([{'title':'x'}]);v=m.validate_condominiums_street_markets(p);self.assertTrue(v['complete']);self.assertFalse(v['certifies']);self.assertEqual(m.validate_condominiums_street_markets({})['level'],'yellow')

if __name__=="__main__":unittest.main()
