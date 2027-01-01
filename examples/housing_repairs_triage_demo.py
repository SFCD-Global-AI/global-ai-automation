"""Demo: Housing repairs triage testable categories (plan/simulation only)."""
import json
import automation_housing_repairs_triage as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.housing_repairs_triage_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
