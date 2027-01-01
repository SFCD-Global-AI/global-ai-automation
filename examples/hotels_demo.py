"""Demo: Hotels assistant (plan/simulation only)."""
import json
import automation_hotels as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.hotels_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
