"""Increment 23: remaining professions + audit next list."""
import unittest
from automation_robot_control import PROFESSION_FAMILIES, PROFESSION_TASKS, ROBOT_CATALOG, profession_catalog, profession_work_plan, robot_catalog
NEW=["accountant_admin_assistant_robot","lawyer_admin_assistant_robot","social_worker_admin_assistant_robot","psychologist_admin_assistant_robot","optician_assistant_robot","nursing_support_assistant_robot","paramedic_support_assistant_robot","pilot_support_assistant_robot","ship_captain_support_assistant_robot","train_driver_support_assistant_robot","journalist_assistant_robot","musician_assistant_robot","sports_coach_assistant_robot","tailor_assistant_robot","shoemaker_assistant_robot","watchmaker_assistant_robot","it_datacenter_technician_assistant_robot","elevator_technician_assistant_robot"]
def plan(f,t,**kw):
 kw.setdefault("supervisor","Ana");kw.setdefault("confirmed_by","Ana");kw.setdefault("supervisor_present",True);kw.setdefault("consent",True);kw.setdefault("license_or_authorization",True);kw.setdefault("responsible_professional","Pro")
 return profession_work_plan(f,t,**kw)
class T(unittest.TestCase):
 def test_counts(self): self.assertEqual(robot_catalog()["count"],226);self.assertEqual(len(PROFESSION_FAMILIES),192)
 def test_present(self):
  fam={e["family"] for v in profession_catalog()["professions"].values() for e in v}
  for f in NEW:self.assertIn(f,fam)
 def test_tasks_plan(self):
  for f in NEW:
   for t in PROFESSION_TASKS[f]:
    r=plan(f,t);self.assertTrue(r["ok"],(f,t,r["reasons"]));self.assertFalse(r["executed"])
 def test_regulated_plan_only(self):
  for f in NEW[:10]+[NEW[-1],NEW[-2]]:self.assertTrue(ROBOT_CATALOG[f]["plan_only"],f)
 def test_professional_required_regulated(self):
  for f in NEW[:10]:self.assertTrue(ROBOT_CATALOG[f]["professional_required"],f)
 def test_missing_professional(self):self.assertFalse(plan(NEW[1],"plan_case_file_checklist",responsible_professional="")["ok"])
 def test_missing_consent(self):self.assertFalse(plan(NEW[0],"plan_document_checklist",consent=False)["ok"])
 def test_people_stop(self):self.assertEqual(plan("tailor_assistant_robot","plan_fabric_cut",people_nearby=True)["decision"],"red")
 def test_refused(self):
  for f,t in [(NEW[0],"file_tax_return"),(NEW[1],"give_legal_advice"),(NEW[3],"diagnose_mental_health"),(NEW[4],"prescribe_lenses"),(NEW[5],"administer_medicine"),(NEW[7],"fly_aircraft"),(NEW[8],"command_ship"),(NEW[9],"drive_train"),(NEW[-1],"repair_elevator_alone")]:self.assertFalse(plan(f,t)["ok"],(f,t))
 def test_unknown(self):self.assertFalse(plan(NEW[10],"fly")["ok"])
 def test_estop(self):self.assertFalse(plan(NEW[11],"carry_instruments",estop=True)["ok"])
 def test_child(self):self.assertEqual(plan("sports_coach_assistant_robot","carry_equipment",child_nearby=True)["decision"],"red")
 def test_ceilings(self):
  for f in NEW:self.assertLessEqual(ROBOT_CATALOG[f]["near_people_mps"],ROBOT_CATALOG[f]["max_speed_mps"])
 def test_tasks_nonempty(self):
  for f in NEW:self.assertGreaterEqual(len(PROFESSION_TASKS[f]),3)
if __name__=="__main__":unittest.main()
