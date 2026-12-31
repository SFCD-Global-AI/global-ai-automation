"""Hospital robots demo (logistics/support, plan/simulation).

Home eldercare is the separate system:
examples/eldercare_robots_demo.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import automation_care_robots as care


def main():
    plan = care._sample_hospital()
    print(json.dumps({
        "system": plan["system"],
        "scope": "hospital logistics/support, never treatment",
        "team_plan_level": plan["level"],
        "order": plan["order"],
        "professional_tasks": plan["professional_tasks"],
        "simulation_events": care.hospital_simulation_plan(
            plan, events=[{"label": "quarto ocupado",
                           "kind": "room_not_empty"}])["events"],
        "self_check": care.run_all_tests(),
        "note": "planning and simulation only; no real robot or "
                "medical device moved; medication stays with the "
                "nurse/pharmacist",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
