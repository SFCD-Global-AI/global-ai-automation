"""Space + deep-sea exploration robots demo (plan/simulation only)."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import automation_exploration_robots as exploration

def main():
    plan = exploration._sample_exploration()
    print(json.dumps({"system": plan["system"], "scope": "lunar survey plan; space/deep-sea domains strictly apart; professional owns launch/EVA/sampling", "team_plan_level": plan["level"], "order": plan["order"], "professional_tasks": plan["professional_tasks"], "simulation_events": exploration.exploration_simulation_plan(plan, events=[{"label":"tempestade solar","kind":"solar_storm_alert"}])["events"], "self_check": exploration.run_all_tests(), "note": "planning/simulation only; no rover, ROV or spacecraft was commanded"}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
