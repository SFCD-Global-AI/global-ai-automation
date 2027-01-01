"""Demo: School real-test script with evidence form (plan/simulation)."""
import json
import automation_school_real_test_script as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.school_real_test_script_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
