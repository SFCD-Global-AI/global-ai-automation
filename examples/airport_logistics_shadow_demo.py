"""Demo: Airport logistics shadow (plan/simulation)."""
import json
import automation_airport_logistics_shadow as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.airport_logistics_shadow_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
