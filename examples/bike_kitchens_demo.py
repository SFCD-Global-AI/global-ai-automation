"""Demo: Bike kitchens testable categories (plan/simulation only)."""
import json
import automation_bike_kitchens as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.bike_kitchens_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
