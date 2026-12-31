"""Eldercare robots demo (home/care home, plan/simulation).

Hospital logistics is the separate system:
examples/hospital_robots_demo.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import automation_care_robots as care


def main():
    plan = care._sample_eldercare()
    print(json.dumps({
        "system": plan["system"],
        "scope": "eldercare at home, with consent",
        "team_plan_level": plan["level"],
        "order": plan["order"],
        "professional_tasks": plan["professional_tasks"],
        "simulation_events": care.eldercare_simulation_plan(
            plan, events=[{"label": "possivel queda",
                           "kind": "possible_fall"}])["events"],
        "self_check": care.run_all_tests(),
        "note": "planning and simulation only; no real robot "
                "moved, nobody recorded; a possible fall is only "
                "an alert for the named caregiver to verify",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
