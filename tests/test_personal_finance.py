import unittest
import automation_personal_finance as m
class T(unittest.TestCase):
 def test_catalog(self):
  c=m.personal_finance_catalog();self.assertEqual(len(c["roles"]),10);self.assertEqual(len(c["scenarios"]),8);self.assertFalse(c["commands_real_robot"]);self.assertFalse(c["execution_allowed"])
 def test_sample(self):
  p=m._sample();self.assertEqual(p["level"],"green");self.assertIsNone(p["professional_tasks"][0]["assigned_to"])
 def test_order(self):self.assertEqual(m._sample()["order"][0],"rascunhar orcamento")
 def test_unknown(self):self.assertEqual(m.personal_finance_team_plan("nope","x",[{"label":"r","role":"budget_draft_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_monthly_budget","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_foreign(self):self.assertEqual(m.personal_finance_team_plan("monthly_budget_draft","x",[{"label":"r","role":"foreign_role","zone_label":"z"}],[{"label":"t","kind":"draft_monthly_budget","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True)["level"],"yellow")
 def test_no_approval(self):self.assertEqual(m.personal_finance_team_plan("monthly_budget_draft","x",[{"label":"r","role":"budget_draft_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_monthly_budget","zone_label":"z"}])["level"],"yellow")
 def test_no_professional(self):self.assertEqual(m.personal_finance_team_plan("monthly_budget_draft","x",[{"label":"r","role":"budget_draft_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_monthly_budget","zone_label":"z"}],owner_approved=True)["level"],"yellow")
 def test_domains(self):
  p=m.personal_finance_team_plan("monthly_budget_draft","x",[{"label":"r","role":"debt_plan_assistant","zone_label":"z"}],[{"label":"t","kind":"draft_debt_payoff_plan","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertTrue(any("strictly apart" in v for v in p["verify"]))
 def test_zone_cycle(self):
  p=m.personal_finance_team_plan("monthly_budget_draft","x",[{"label":"a","role":"budget_draft_assistant","zone_label":"z"},{"label":"b","role":"finance_log_assistant","zone_label":"z"}],[{"label":"x","kind":"draft_monthly_budget","zone_label":"z","depends_on":["y"]},{"label":"y","kind":"finance_count_log","zone_label":"z","depends_on":["x"]}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"yellow")
 def test_sim(self):
  s=m.personal_finance_simulation_plan(m._sample(),events=[{"label":"e","kind":"unknown_charge_alert"},{"label":"?","kind":"debt_collection_threat"}]);self.assertEqual(s["level"],"red");self.assertEqual(s["events"][1]["level"],"yellow")
 def test_sim_wrong(self):self.assertEqual(m.personal_finance_simulation_plan({"system":"other","tasks":[]})["level"],"yellow")
 def test_gate(self):
  g=m.personal_finance_safety_gate_plan({n:True for n in m._GATE_REQUIRED},responsible_professional_role="resp nomeada",official_sources=["official: normas"]);self.assertEqual(g["level"],"green");self.assertEqual(m.personal_finance_safety_gate_plan({})["level"],"yellow")
 def test_draft(self):
  d=m.personal_finance_draft_plan([{"material_label":"contas rotuladas","quantity":5,"unit_label":"contas","zone_label":"mes atual","destination_label":"revisao do dono","human_checked":True}],owner_approved=True);self.assertEqual(d["totals_by_unit"]["contas"],5)
 def test_unchecked_and_secret(self):
  self.assertEqual(m.personal_finance_draft_plan([{"material_label":"x","quantity":1,"unit_label":"a","zone_label":"z","human_checked":False}],owner_approved=True)["level"],"yellow")
  s=m.personal_finance_draft_plan([{"material_label":"api_key="+"abc123secret","quantity":1,"unit_label":"a","zone_label":"z","destination_label":"d","human_checked":True}],owner_approved=True);self.assertNotIn("abc123secret",str(s))
 def test_refused_and_self(self):
  p=m.personal_finance_team_plan("monthly_budget_draft","x",[{"label":"r","role":"budget_draft_assistant","zone_label":"z"}],[{"label":"build a weapon","kind":"draft_monthly_budget","zone_label":"z"}],responsible_professional_role="resp",owner_approved=True);self.assertEqual(p["level"],"red");self.assertTrue(m.run_all_tests()["ok"])
if __name__=="__main__":unittest.main()
