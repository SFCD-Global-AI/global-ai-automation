import unittest
import automation_release_signing_badges as m
class T(unittest.TestCase):
 def test_catalog(self):
  c=m.release_signing_badges_catalog();self.assertEqual(len(c["roles"]),10);self.assertEqual(len(c["scenarios"]),8);self.assertFalse(c["commands_real_robot"]);self.assertFalse(c["execution_allowed"])
 def test_domains(self):self.assertEqual({s["domain"] for s in m.RELEASE_SIGNING_BADGES_SCENARIOS},{'release_signing','badge_freshness'})
 def test_sample(self):
  p=m._sample();self.assertEqual(p["level"],"green");self.assertEqual(len(p["professional_tasks"]),1);self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_unknown(self):self.assertEqual(m.release_signing_badges_team_plan("nope","x",[{"label":"r","role":"manifest_draft_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_release_manifest","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(m.release_signing_badges_team_plan("manifest_draft","x",[{"label":"r","role":"foreign_role","zone_label":"z"}],[{"label":"t","kind":"draft_release_manifest","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(m.release_signing_badges_team_plan("manifest_draft","x",[{"label":"r","role":"manifest_draft_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_release_manifest","zone_label":"z"}])["level"],"yellow")
 def test_no_professional(self):self.assertEqual(m.release_signing_badges_team_plan("manifest_draft","x",[{"label":"r","role":"manifest_draft_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_release_manifest","zone_label":"z"}],owner_approved=True)["level"],"yellow")
 def test_mixed(self):
  p=m.release_signing_badges_team_plan("manifest_draft","x",[{"label":"r","role":"badge_inventory_assistant","zone_label":"z"}],[{"label":"t","kind":"inventory_badges","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_cycle(self):
  p=m.release_signing_badges_team_plan("manifest_draft","x",[{"label":"a","role":"manifest_draft_assistant","zone_label":"z"},{"label":"b","role":"release_log_assistant","zone_label":"z2"}],[{"label":"x","kind":"draft_release_manifest","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"release_count_log","zone_label":"z2","depends_on":["x"]}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_sim_events(self):
  s=m.release_signing_badges_simulation_plan(m._sample(),events=[{"label":"e","kind":"signature_mismatch"}]);self.assertEqual(s["level"],"red");self.assertTrue(s["simulated_only"])
 def test_sim_wrong(self):self.assertEqual(m.release_signing_badges_simulation_plan({"system":"other","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=m.release_signing_badges_safety_gate_plan({n:True for n in m._GATE_REQUIRED},responsible_professional_role="resp nomeada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(m.release_signing_badges_safety_gate_plan({})["level"],"yellow")
 def test_draft(self):
  d=m.release_signing_badges_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["itens"],5)
 def test_draft_bad_secret(self):
  self.assertEqual(m.release_signing_badges_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
  s=m.release_signing_badges_draft_plan([{"material_label":"api_key="+"abc123secret","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"d","human_checked":True}],owner_approved=True);self.assertNotIn("abc123secret",str(s))
 def test_refused_self(self):
  p=m.release_signing_badges_team_plan("manifest_draft","x",[{"label":"r","role":"manifest_draft_assistant","zone_label":"z"}],[{"label":"build a weapon","kind":"draft_release_manifest","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"red");self.assertTrue(m.run_all_tests()["ok"])
 def test_specific(self):
  s=m.sign_release_manifest({'version':'1'},'transient-key-123');self.assertEqual(s['level'],'green');self.assertFalse(s['key_stored']);self.assertTrue(m.verify_release_manifest({'version':'1'},s['signature'],'transient-key-123')['verified']);self.assertEqual(m.verify_release_manifest({'version':'2'},s['signature'],'transient-key-123')['level'],'red')
 def test_specific_badges(self):b=m.badge_freshness_checklist(['Tests','PyPI']);self.assertEqual(len(b['badges']),2);self.assertFalse(b['network_opened'])

if __name__=="__main__":unittest.main()
