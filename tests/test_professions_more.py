"""Increment 22: missing professions (trades + vet/dental assistants)."""
import unittest
from automation_robot_control import (
    PROFESSION_FAMILIES, PROFESSION_TASKS, ROBOT_CATALOG,
    profession_catalog, profession_work_plan, robot_catalog)

NEW = {
 "electrician_assistant_robot": "plan_electrical_work",
 "plumber_assistant_robot": "inspect_leak_plan",
 "carpenter_assistant_robot": "sand_wood",
 "auto_mechanic_assistant_robot": "inspect_vehicle_plan",
 "hvac_technician_assistant_robot": "plan_hvac_service",
 "locksmith_admin_assistant_robot": "verify_authorization_checklist",
 "building_painter_assistant_robot": "paint_wall_plan",
 "gardener_landscaper_robot": "water_plants",
 "bicycle_mechanic_assistant_robot": "inspect_bicycle_plan",
 "appliance_repair_assistant_robot": "plan_appliance_repair",
 "veterinary_assistant_robot": "plan_exam_support",
 "dental_assistant_robot": "plan_chair_setup",
}
def plan(family, task, **kw):
    kw.setdefault("supervisor", "Ana"); kw.setdefault("confirmed_by", "Ana")
    kw.setdefault("supervisor_present", True); kw.setdefault("consent", True)
    kw.setdefault("license_or_authorization", True)
    kw.setdefault("responsible_professional", "Pro Responsável")
    return profession_work_plan(family, task, **kw)

class MissingProfessionsTests(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(robot_catalog()["count"], 193)
        self.assertEqual(len(PROFESSION_FAMILIES), 159)
    def test_new_families_present_grouped(self):
        grouped = profession_catalog()["professions"]
        self.assertIn("trades", grouped)
        families = {e["family"] for v in grouped.values() for e in v}
        for family in NEW: self.assertIn(family, families)
    def test_each_new_task_plans_without_executing(self):
        for family, tasks in PROFESSION_TASKS.items():
            if family in NEW:
                for task in tasks:
                    r = plan(family, task)
                    self.assertTrue(r["ok"], (family, task, r["reasons"]))
                    self.assertFalse(r["executed"]); self.assertTrue(r["simulation"])
    def test_critical_plan_only(self):
        for family in ("electrician_assistant_robot","hvac_technician_assistant_robot",
                       "locksmith_admin_assistant_robot","veterinary_assistant_robot",
                       "dental_assistant_robot"):
            self.assertTrue(ROBOT_CATALOG[family]["plan_only"], family)
            self.assertTrue(ROBOT_CATALOG[family]["professional_required"], family)
    def test_missing_professional_blocks(self):
        r = plan("electrician_assistant_robot","plan_electrical_work",responsible_professional="")
        self.assertFalse(r["ok"])
    def test_missing_consent_blocks(self):
        r = plan("plumber_assistant_robot","inspect_leak_plan",consent=False)
        self.assertFalse(r["ok"])
    def test_people_nearby_stops_hazardous(self):
        for family, task in (("carpenter_assistant_robot","sand_wood"),
                             ("building_painter_assistant_robot","paint_wall_plan"),
                             ("gardener_landscaper_robot","water_plants")):
            self.assertEqual(plan(family,task,people_nearby=True)["decision"],"red",family)
    def test_refused_tasks(self):
        for family, task in (("locksmith_admin_assistant_robot","bypass_lock"),
                             ("electrician_assistant_robot","work_on_live_wire"),
                             ("hvac_technician_assistant_robot","handle_refrigerant"),
                             ("veterinary_assistant_robot","diagnose_animal"),
                             ("dental_assistant_robot","treat_tooth")):
            self.assertFalse(plan(family,task)["ok"],(family,task))
    def test_unknown_task_refused(self):
        self.assertFalse(plan("gardener_landscaper_robot","fly")["ok"])
    def test_estop_blocks(self):
        self.assertFalse(plan("gardener_landscaper_robot","water_plants",estop=True)["ok"])
    def test_child_nearby_blocks(self):
        self.assertEqual(plan("carpenter_assistant_robot","sand_wood",child_nearby=True)["decision"],"red")
    def test_conservative_ceilings(self):
        for family in NEW:
            p=ROBOT_CATALOG[family]
            self.assertLessEqual(p["near_people_mps"],p["max_speed_mps"],family)
            self.assertTrue(PROFESSION_TASKS[family],family)
if __name__ == "__main__": unittest.main()
