"""Demo: Demo and simulator for all systems (plan/simulation only)."""
import json
import automation_demo_simulator_all as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.demo_simulator_all_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
