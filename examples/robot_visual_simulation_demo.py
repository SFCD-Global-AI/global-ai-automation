"""Demo: Clickable visual simulation of robot systems (plan/simulation only)."""
import json
import automation_robot_visual_simulation as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.robot_visual_simulation_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
