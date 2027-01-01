"""Demo: Migrant welcome logistics testable categories (plan/simulation only)."""
import json
import automation_migrant_welcome as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.migrant_welcome_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
