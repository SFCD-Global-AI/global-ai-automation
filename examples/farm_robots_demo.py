"""Farm / harvest robots demo (plan/simulation only)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import automation_farm_robots as farm


def main():
    plan = farm._sample_farm()
    print(json.dumps({
        "system": plan["system"],
        "scope": "farm/harvest support, never chemical spraying",
        "team_plan_level": plan["level"],
        "order": plan["order"],
        "professional_tasks": plan["professional_tasks"],
        "simulation_events": farm.farm_simulation_plan(
            plan, events=[{"label": "pessoa na fileira",
                           "kind": "person_or_animal_in_row"}])["events"],
        "self_check": farm.run_all_tests(),
        "note": "planning and simulation only; no real robot, "
                "drone or tractor moved; spraying stays with the "
                "licensed professional",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
