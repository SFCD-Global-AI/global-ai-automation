"""Sewer/drain robots demo (plan/simulation only)."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import automation_sewer_drain_robots as sewer

def main():
    plan = sewer._sample_sewer()
    print(json.dumps({"system": plan["system"], "scope": "pipe camera locates blockage; water-jet support planned; professional operates", "team_plan_level": plan["level"], "order": plan["order"], "professional_tasks": plan["professional_tasks"], "simulation_events": sewer.sewer_drain_simulation_plan(plan, events=[{"label":"gas","kind":"gas_alarm"}])["events"], "self_check": sewer.run_all_tests(), "note": "planning/simulation only; no robot, jet or person entered a manhole"}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
