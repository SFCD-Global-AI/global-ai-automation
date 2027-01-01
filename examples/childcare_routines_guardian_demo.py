"""Demo: Childcare routines with guardian testable categories (plan/simulation only)."""
import json
import automation_childcare_routines_guardian as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.childcare_routines_guardian_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
