"""Demo: Small shops testable categories (plan/simulation only)."""
import json
import automation_small_shops_testable as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.small_shops_testable_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
