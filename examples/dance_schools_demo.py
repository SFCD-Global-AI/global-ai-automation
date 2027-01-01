"""Demo: Dance schools (plan/simulation)."""
import json
import automation_dance_schools as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.dance_schools_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
