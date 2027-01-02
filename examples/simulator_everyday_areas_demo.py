"""Demo: Simulator everyday areas (plan/simulation)."""
import json
import automation_simulator_everyday_areas as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.simulator_everyday_areas_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
