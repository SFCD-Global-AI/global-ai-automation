"""Demo: Restaurants assistant (plan/simulation only)."""
import json
import automation_restaurants as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.restaurants_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
