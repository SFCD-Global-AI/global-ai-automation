"""Firefighter robots demo (fire/collapse/flood, plan/simulation).

Beach drowning support is the separate beach lifesaving system:
examples/beach_lifesaving_robots_demo.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import automation_lifesaving_robots as rescue


def main():
    plan = rescue._sample_firefighter()
    print(json.dumps({
        "system": plan["system"],
        "scope": "fire, collapse, flood, landslide, hazmat",
        "mission_plan_level": plan["level"],
        "order": plan["order"],
        "professional_tasks": plan["professional_tasks"],
        "simulation_events": rescue.firefighter_simulation_plan(
            plan, events=[{"label": "agua subindo",
                           "kind": "water_rising"}])["events"],
        "self_check": rescue.run_all_tests(),
        "note": "planning and simulation only; no real robot moved; "
                "in a real emergency call the fire service / local "
                "emergency number",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
