"""Teaching + library robots demo (plan/simulation only)."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import automation_teaching_library_robots as tl

def main():
    plan = tl._sample_teaching_library()
    print(json.dumps({"system": plan["system"], "scope": "library shelving plan; teacher/librarian in charge; never records children", "team_plan_level": plan["level"], "order": plan["order"], "professional_tasks": plan["professional_tasks"], "simulation_events": tl.teaching_library_simulation_plan(plan, events=[{"label":"crianca","kind":"child_distressed"}])["events"], "self_check": tl.run_all_tests(), "note": "planning/simulation only; no robot taught, supervised or recorded anyone"}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
