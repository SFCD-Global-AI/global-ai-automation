"""Demo: Civil emergencies testable categories (plan/simulation only)."""
import json
import automation_civil_emergencies_testable as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.civil_emergencies_testable_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
