"""Demo: Guided tours all audiences (plan/simulation)."""
import json
import automation_guided_tours_all_audiences as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.guided_tours_all_audiences_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
