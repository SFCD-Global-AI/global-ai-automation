"""Demo: Youth mentoring labels testable categories (plan/simulation only)."""
import json
import automation_youth_mentoring as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.youth_mentoring_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
