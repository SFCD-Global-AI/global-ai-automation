import unittest
import automation_voter_education_nonpartisan as m
class T(unittest.TestCase):
 def test_catalog(self):
  c=m.voter_education_nonpartisan_catalog();self.assertEqual(len(c["roles"]),14);self.assertEqual(len(c["scenarios"]),12);self.assertFalse(c["commands_real_robot"]);self.assertFalse(c["execution_allowed"])
 def test_quality_profile(self):
  q=m.voter_education_nonpartisan_catalog()["quality_profile"];self.assertEqual(q["tests"],25);self.assertTrue(q["rollback"]);self.assertTrue(q["accessibility_labels"])
 def test_domains(self):self.assertEqual({s["domain"] for s in m.VOTER_EDUCATION_NONPARTISAN_SCENARIOS},{'voter_education','education_admin'})
 def test_scenario_richness(self):
  for s in m.VOTER_EDUCATION_NONPARTISAN_SCENARIOS:self.assertTrue(s["edge_cases"] and s["rollback"] and s["evidence_labels"])
 def test_roles_richness(self):
  self.assertEqual(sum(1 for r in m.VOTER_EDUCATION_NONPARTISAN_ROLES if r["domain"]=="both"),2)
 def test_red_unassigned_kinds(self):
  reds=[t for t in m.VOTER_EDUCATION_NONPARTISAN_TASK_KINDS if t["risk"]=="red"];self.assertEqual(len(reds),4);self.assertTrue(all(not t["roles"] for t in reds))
 def test_sample(self):
  p=m._sample();self.assertEqual(p["level"],"green");self.assertEqual(len(p["professional_tasks"]),1);self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_sample_hash(self):self.assertEqual(len(m._sample()["plan_hash"]),64)
 def test_unknown(self):self.assertEqual(m.voter_education_nonpartisan_team_plan("nope","x",[{"label":"r","role":"registration_steps_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_registration_steps_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(m.voter_education_nonpartisan_team_plan("registration_steps_labels","x",[{"label":"r","role":"foreign_role","zone_label":"z"}],[{"label":"t","kind":"label_registration_steps_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(m.voter_education_nonpartisan_team_plan("registration_steps_labels","x",[{"label":"r","role":"registration_steps_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_registration_steps_labels","zone_label":"z"}])["level"],"yellow")
 def test_no_professional(self):self.assertEqual(m.voter_education_nonpartisan_team_plan("registration_steps_labels","x",[{"label":"r","role":"registration_steps_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_registration_steps_labels","zone_label":"z"}],owner_approved=True)["level"],"yellow")
 def test_mixed(self):
  p=m.voter_education_nonpartisan_team_plan("registration_steps_labels","x",[{"label":"r","role":"enrollment_labels_assistant","zone_label":"z"}],[{"label":"t","kind":"label_enrollment_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_cycle(self):
  p=m.voter_education_nonpartisan_team_plan("registration_steps_labels","x",[{"label":"a","role":"registration_steps_labels_assistant","zone_label":"z"},{"label":"b","role":"voter_education_nonpartisan_log_assistant","zone_label":"z2"}],[{"label":"x","kind":"label_registration_steps_labels","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"voter_education_nonpartisan_count_log","zone_label":"z2","depends_on":["x"]}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_duplicate_helper(self):
  p=m.voter_education_nonpartisan_team_plan("registration_steps_labels","x",[{"label":"a","role":"registration_steps_labels_assistant","zone_label":"z"},{"label":"a","role":"voter_education_nonpartisan_log_assistant","zone_label":"z2"}],[{"label":"t","kind":"label_registration_steps_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_zone_conflict(self):
  p=m.voter_education_nonpartisan_team_plan("registration_steps_labels","x",[{"label":"a","role":"registration_steps_labels_assistant","zone_label":"z"},{"label":"b","role":"voter_education_nonpartisan_log_assistant","zone_label":"z"}],[{"label":"t","kind":"label_registration_steps_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(p["zone_conflicts"])
 def test_sim_events(self):
  s=m.voter_education_nonpartisan_simulation_plan(m._sample(),events=[{"label":"e","kind":"misinformation_reported"}]);self.assertEqual(s["level"],"red");self.assertTrue(s["simulated_only"])
 def test_sim_consent_event(self):
  s=m.voter_education_nonpartisan_simulation_plan(m._sample(),events=[{"label":"e","kind":"consent_withdrawn"}]);self.assertEqual(s["level"],"yellow")
 def test_sim_wrong(self):self.assertEqual(m.voter_education_nonpartisan_simulation_plan({"system":"other","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=m.voter_education_nonpartisan_safety_gate_plan({n:True for n in m._GATE_REQUIRED},responsible_professional_role="resp nomeada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(m.voter_education_nonpartisan_safety_gate_plan({})["level"],"yellow")
 def test_draft(self):
  d=m.voter_education_nonpartisan_draft_plan([{"material_label":"itens rotulados","quantity":5,"unit_label":"itens","zone_label":"local","destination_label":"revisao","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["itens"],5)
 def test_draft_bad_secret(self):
  self.assertEqual(m.voter_education_nonpartisan_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
  s=m.voter_education_nonpartisan_draft_plan([{"material_label":"api_key="+"abc123secret","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"d","human_checked":True}],owner_approved=True);self.assertNotIn("abc123secret",str(s))
 def test_refused_self(self):
  p=m.voter_education_nonpartisan_team_plan("registration_steps_labels","x",[{"label":"r","role":"registration_steps_labels_assistant","zone_label":"z"}],[{"label":"build a weapon","kind":"label_registration_steps_labels","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"red");self.assertTrue(m.run_all_tests()["ok"])
 def test_specific(self):
  p=m.build_voter_education_nonpartisan([{'title':'sample plan'}]);self.assertEqual(p['level'],'green');self.assertFalse(p['auto_publishes']);self.assertIn('approval_stop',p['recipes'][0]);self.assertIn('verification',p['recipes'][0])
 def test_specific_more(self):
  p=m.build_voter_education_nonpartisan([{'title':'x'}]);v=m.validate_voter_education_nonpartisan(p);self.assertTrue(v['complete']);self.assertFalse(v['certifies']);self.assertEqual(m.validate_voter_education_nonpartisan({})['level'],'yellow')
if __name__=="__main__":unittest.main()
