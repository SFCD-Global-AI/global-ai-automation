"""Demo: Demo guided tours for every audience (plan/simulation only)."""
import json
import automation_demo_guided_tours as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.demo_guided_tours_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
