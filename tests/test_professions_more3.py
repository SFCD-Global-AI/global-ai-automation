"""Increment 24: queued professions, duplicate-checked."""
import unittest
from automation_robot_control import PROFESSION_FAMILIES, PROFESSION_TASKS, ROBOT_CATALOG, profession_catalog, profession_work_plan, robot_catalog
NEW=["physician_admin_assistant_robot","dentist_admin_assistant_robot","physiotherapist_support_assistant_robot","radiology_support_assistant_robot","midwife_support_assistant_robot","pharmacist_admin_assistant_robot","air_traffic_controller_shadow_assistant_robot","dispatcher_admin_assistant_robot","customs_admin_assistant_robot","court_admin_assistant_robot","translator_interpreter_assistant_robot","architect_assistant_robot","civil_engineer_assistant_robot","land_surveyor_assistant_robot"]
REFUSED=["diagnose_patient","treat_tooth","prescribe_treatment","interpret_radiology_exam","deliver_baby","dispense_medicine","control_air_traffic","submit_official_filing","clear_customs","decide_court_case","certify_translation","sign_architectural_project","approve_structural_design","certify_land_boundary"]
def plan(f,t,**kw):
 kw.setdefault("supervisor","Ana");kw.setdefault("confirmed_by","Ana");kw.setdefault("supervisor_present",True);kw.setdefault("consent",True);kw.setdefault("license_or_authorization",True);kw.setdefault("responsible_professional","Pro")
 return profession_work_plan(f,t,**kw)
class QueuedProfessionsTests(unittest.TestCase):
 def test_counts(self): self.assertEqual(robot_catalog()["count"],207);self.assertEqual(len(PROFESSION_FAMILIES),173)
 def test_new_present_once(self):
  fam=[e["family"] for v in profession_catalog()["professions"].values() for e in v]
  for f in NEW: self.assertEqual(fam.count(f),1,f)
 def test_all_tasks_plan(self):
  for f in NEW:
   self.assertTrue(ROBOT_CATALOG[f]["plan_only"],f)
   self.assertTrue(ROBOT_CATALOG[f]["professional_required"],f)
   for t in PROFESSION_TASKS[f]: self.assertTrue(plan(f,t)["ok"],(f,t,plan(f,t)))
 def test_missing_professional(self): self.assertFalse(plan(NEW[0],"plan_record_index",responsible_professional="")["ok"])
 def test_missing_consent(self): self.assertFalse(plan(NEW[0],"plan_record_index",consent=False)["ok"])
 def test_missing_license(self): self.assertFalse(plan(NEW[6],"plan_logbook_draft",license_or_authorization=False)["ok"])
 def test_refused(self):
  for f,t in zip(NEW,REFUSED): self.assertFalse(plan(f,t)["ok"],(f,t))
 def test_at_least_three_tasks(self):
  for f in NEW:self.assertGreaterEqual(len(PROFESSION_TASKS[f]),3)
if __name__=="__main__":unittest.main()
