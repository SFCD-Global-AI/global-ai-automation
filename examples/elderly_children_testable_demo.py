"""Demo: Elderly and children testable categories (plan/simulation only)."""
import json
import automation_elderly_children_testable as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.elderly_children_testable_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
