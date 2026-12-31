"""Classroom teacher robots demo (plan/simulation only)."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import automation_classroom_teacher_robots as ct
def main():
 plan=ct._sample_classroom_teacher()
 print(json.dumps({"system":plan["system"],"scope":"teacher-present guided lesson; no grades/discipline/child data","team_plan_level":plan["level"],"order":plan["order"],"professional_tasks":plan["professional_tasks"],"simulation_events":ct.classroom_teacher_simulation_plan(plan,events=[{"label":"professora saiu","kind":"teacher_leaves_room"}])["events"],"self_check":ct.run_all_tests(),"note":"planning/simulation only; human teacher always responsible and present"},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
