"""Demo: Family farming testable categories (plan/simulation only)."""
import json
import automation_family_farming_testable as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.family_farming_testable_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
