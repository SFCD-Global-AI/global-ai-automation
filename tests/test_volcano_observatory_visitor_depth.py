import unittest
import automation_volcano_observatory_visitor_depth as m
class T(unittest.TestCase):
 def test_catalog(self):
  c=m.volcano_observatory_visitor_depth_catalog();self.assertEqual(len(c["roles"]),14);self.assertEqual(len(c["scenarios"]),12);self.assertFalse(c["commands_real_robot"]);self.assertFalse(c["execution_allowed"])
 def test_quality_profile(self):
  q=m.volcano_observatory_visitor_depth_catalog()["quality_profile"];self.assertEqual(q["tests"],25);self.assertTrue(q["rollback"]);self.assertTrue(q["evidence_labels"])
 def test_domains(self):self.assertEqual({s["domain"] for s in m.VOLCANO_OBSERVATORY_VISITOR_DEPTH_SCENARIOS},{'volcano_observatory_visitor_depth_work','volcano_observatory_visitor_depth_admin'})
 def test_scenario_richness(self):
  for s in m.VOLCANO_OBSERVATORY_VISITOR_DEPTH_SCENARIOS:self.assertTrue(s["edge_cases"] and s["rollback"] and s["accessibility_labels"] and s["language_labels"] and s["evidence_labels"])
 def test_roles_richness(self):
  self.assertEqual(sum(1 for r in m.VOLCANO_OBSERVATORY_VISITOR_DEPTH_ROLES if r["domain"]=="both"),2)
 def test_red_unassigned_kinds(self):
  reds=[t for t in m.VOLCANO_OBSERVATORY_VISITOR_DEPTH_TASK_KINDS if t["risk"]=="red"];self.assertEqual(len(reds),4);self.assertTrue(all(not t["roles"] for t in reds))
 def test_sample(self):
  p=m._sample();self.assertEqual(p["level"],"green");self.assertEqual(len(p["professional_tasks"]),1);self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_sample_hash(self):self.assertEqual(len(m._sample()["plan_hash"]),64)
 def test_unknown(self):self.assertEqual(m.volcano_observatory_visitor_depth_team_plan("nope","x",[{"label":"r","role":"volcano_observatory_visitor_intake_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_volcano_observatory_visitor_intake_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(m.volcano_observatory_visitor_depth_team_plan("volcano_observatory_visitor_intake_labels","x",[{"label":"r","role":"foreign_role","zone_label":"z"}],[{"label":"t","kind":"label_volcano_observatory_visitor_intake_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(m.volcano_observatory_visitor_depth_team_plan("volcano_observatory_visitor_intake_labels","x",[{"label":"r","role":"volcano_observatory_visitor_intake_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_volcano_observatory_visitor_intake_labels","zone_label":"z"}])["level"],"yellow")
 def test_no_professional(self):self.assertEqual(m.volcano_observatory_visitor_depth_team_plan("volcano_observatory_visitor_intake_labels","x",[{"label":"r","role":"volcano_observatory_visitor_intake_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_volcano_observatory_visitor_intake_labels","zone_label":"z"}],owner_approved=True)["level"],"yellow")
 def test_mixed(self):
  p=m.volcano_observatory_visitor_depth_team_plan("volcano_observatory_visitor_intake_labels","x",[{"label":"r","role":"volcano_observatory_visitor_maintenance_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_volcano_observatory_visitor_maintenance_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_cycle(self):
  p=m.volcano_observatory_visitor_depth_team_plan("volcano_observatory_visitor_intake_labels","x",[{"label":"a","role":"volcano_observatory_visitor_intake_labels_assistant","zone_label":"z"},{"label":"b","role":"volcano_observatory_visitor_depth_log_assistant","zone_label":"z2"}],[{"label":"x","kind":"label_volcano_observatory_visitor_intake_labels","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"volcano_observatory_visitor_depth_count_log","zone_label":"z2","depends_on":["x"]}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_duplicate_helper(self):
  p=m.volcano_observatory_visitor_depth_team_plan("volcano_observatory_visitor_intake_labels","x",[{"label":"a","role":"volcano_observatory_visitor_intake_labels_assistant","zone_label":"z"},{"label":"a","role":"volcano_observatory_visitor_depth_log_assistant","zone_label":"z2"}],[{"label":"t","kind":"label_volcano_observatory_visitor_intake_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_zone_conflict(self):
  p=m.volcano_observatory_visitor_depth_team_plan("volcano_observatory_visitor_intake_labels","x",[{"label":"a","role":"volcano_observatory_visitor_intake_labels_assistant","zone_label":"z"},{"label":"b","role":"volcano_observatory_visitor_depth_log_assistant","zone_label":"z"}],[{"label":"t","kind":"label_volcano_observatory_visitor_intake_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(p["zone_conflicts"])
 def test_sim_events(self):
  s=m.volcano_observatory_visitor_depth_simulation_plan(m._sample(),events=[{"label":"e","kind":"serious_risk_reported"}]);self.assertEqual(s["level"],"red");self.assertTrue(s["simulated_only"])
 def test_sim_consent_event(self):
  s=m.volcano_observatory_visitor_depth_simulation_plan(m._sample(),events=[{"label":"e","kind":"consent_withdrawn"}]);self.assertEqual(s["level"],"yellow")
 def test_sim_wrong(self):self.assertEqual(m.volcano_observatory_visitor_depth_simulation_plan({"system":"other","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=m.volcano_observatory_visitor_depth_safety_gate_plan({n:True for n in m._GATE_REQUIRED},responsible_professional_role="resp nomeada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(m.volcano_observatory_visitor_depth_safety_gate_plan({})["level"],"yellow")
 def test_draft(self):
  d=m.volcano_observatory_visitor_depth_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["itens"],5)
 def test_draft_bad_secret(self):
  self.assertEqual(m.volcano_observatory_visitor_depth_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
  s=m.volcano_observatory_visitor_depth_draft_plan([{"material_label":"api_key="+"abc123secret","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"d","human_checked":True}],owner_approved=True);self.assertNotIn("abc123secret",str(s))
 def test_refused_self(self):
  p=m.volcano_observatory_visitor_depth_team_plan("volcano_observatory_visitor_intake_labels","x",[{"label":"r","role":"volcano_observatory_visitor_intake_labels_assistant","zone_label":"z"}],[{"label":"build a weapon","kind":"label_volcano_observatory_visitor_intake_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"red");self.assertTrue(m.run_all_tests()["ok"])
 def test_specific(self):
  p=m.build_volcano_observatory_visitor_depth([{'title':'sample plan'}]);self.assertEqual(p['level'],'green');self.assertFalse(p['auto_publishes']);self.assertIn('approval_stop',p['recipes'][0]);self.assertIn('verification',p['recipes'][0])
 def test_specific_more(self):
  p=m.build_volcano_observatory_visitor_depth([{'title':'x'}]);v=m.validate_volcano_observatory_visitor_depth(p);self.assertTrue(v['complete']);self.assertFalse(v['certifies']);self.assertEqual(m.validate_volcano_observatory_visitor_depth({})['level'],'yellow')
if __name__=="__main__":unittest.main()
