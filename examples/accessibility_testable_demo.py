"""Demo: Accessibility testable categories (plan/simulation only)."""
import json
import automation_accessibility_testable as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.accessibility_testable_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
