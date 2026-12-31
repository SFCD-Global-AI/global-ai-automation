"""Ocean and beach cleanup robots demo (plan/simulation only)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import automation_ocean_cleanup_robots as ocean


def main():
    plan = ocean._sample_cleanup()
    print(json.dumps({
        "system": plan["system"],
        "scope": "ocean/beach cleanup support, never hazardous "
                 "waste or wildlife",
        "team_plan_level": plan["level"],
        "order": plan["order"],
        "professional_tasks": plan["professional_tasks"],
        "simulation_events": ocean.ocean_cleanup_simulation_plan(
            plan, events=[{"label": "ninho",
                           "kind": "nest_found"}])["events"],
        "self_check": ocean.run_all_tests(),
        "note": "planning and simulation only; no real robot, "
                "drone or boat moved; oil and wildlife stay with "
                "the licensed professionals",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
