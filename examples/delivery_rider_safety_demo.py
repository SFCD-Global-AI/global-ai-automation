"""Demo: Delivery rider safety (plan/simulation)."""
import json
import automation_delivery_rider_safety as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.delivery_rider_safety_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
