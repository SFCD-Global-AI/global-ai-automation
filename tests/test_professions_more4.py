"""Increment 25: remaining professions, duplicate-checked."""
import unittest
from automation_robot_control import PROFESSION_FAMILIES, PROFESSION_TASKS, ROBOT_CATALOG, profession_catalog, profession_work_plan, robot_catalog
NEW=["real_estate_admin_assistant_robot","insurance_admin_assistant_robot","bank_admin_assistant_robot","human_resources_admin_assistant_robot","marketing_assistant_robot","graphic_designer_assistant_robot","photographer_assistant_robot","actor_dancer_support_assistant_robot","beekeeper_assistant_robot","fisher_support_assistant_robot","crane_operator_shadow_assistant_robot","road_driver_shadow_assistant_robot","butcher_assistant_robot","florist_assistant_robot","jeweler_assistant_robot","blacksmith_assistant_robot","glassblower_assistant_robot","potter_assistant_robot","weaver_assistant_robot"]
REFUSED=["sign_real_estate_contract","approve_insurance_claim","approve_bank_loan","hire_or_fire_employee","publish_advertisement","publish_design","publish_photo","perform_on_stage","open_beehive_alone","fish_alone","operate_crane","drive_vehicle","slaughter_animal","sell_flowers","appraise_jewelry","forge_hot_metal_alone","blow_glass_alone","fire_kiln_alone","operate_loom_alone"]
def plan(f,t,**kw):
 kw.setdefault("supervisor","Ana");kw.setdefault("confirmed_by","Ana");kw.setdefault("supervisor_present",True);kw.setdefault("consent",True);kw.setdefault("license_or_authorization",True);kw.setdefault("responsible_professional","Pro")
 return profession_work_plan(f,t,**kw)
class RemainingProfessionsTests(unittest.TestCase):
 def test_counts(self): self.assertEqual(robot_catalog()["count"],226);self.assertEqual(len(PROFESSION_FAMILIES),192)
 def test_new_present_once(self):
  fam=[e["family"] for v in profession_catalog()["professions"].values() for e in v]
  for f in NEW: self.assertEqual(fam.count(f),1,f)
 def test_all_tasks_plan(self):
  for f in NEW:
   self.assertTrue(ROBOT_CATALOG[f]["plan_only"],f)
   self.assertTrue(ROBOT_CATALOG[f]["professional_required"],f)
   for t in PROFESSION_TASKS[f]: self.assertTrue(plan(f,t)["ok"],(f,t,plan(f,t)))
 def test_missing_professional(self): self.assertFalse(plan(NEW[0],"plan_listing_checklist",responsible_professional="")["ok"])
 def test_missing_consent(self): self.assertFalse(plan(NEW[0],"plan_listing_checklist",consent=False)["ok"])
 def test_missing_license(self): self.assertFalse(plan(NEW[10],"shadow_lift_plan_draft",license_or_authorization=False)["ok"])
 def test_refused(self):
  for f,t in zip(NEW,REFUSED): self.assertFalse(plan(f,t)["ok"],(f,t))
 def test_at_least_three_tasks(self):
  for f in NEW:self.assertGreaterEqual(len(PROFESSION_TASKS[f]),3)
if __name__=="__main__":unittest.main()
