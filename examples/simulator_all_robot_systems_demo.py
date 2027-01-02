"""Demo: Simulator all robot systems (plan/simulation)."""
import json
import automation_simulator_all_robot_systems as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.simulator_all_robot_systems_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
