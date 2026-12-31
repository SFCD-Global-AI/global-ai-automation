"""Beach lifesaving robots demo (BEACH ONLY, plan/simulation).

Fire/collapse/flood are the separate firefighter system:
examples/firefighter_robots_demo.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import automation_lifesaving_robots as rescue


def main():
    plan = rescue._sample_beach()
    print(json.dumps({
        "system": plan["system"],
        "scope": "beach only",
        "mission_plan_level": plan["level"],
        "order": plan["order"],
        "professional_tasks": plan["professional_tasks"],
        "simulation_events": rescue.beach_lifesaving_simulation_plan(
            plan, events=[{"label": "sinal possivel",
                           "kind": "possible_signal"}])["events"],
        "self_check": rescue.run_all_tests(),
        "note": "planning and simulation only; no real robot moved; "
                "in a real emergency call the beach lifeguard and "
                "the local emergency number",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
