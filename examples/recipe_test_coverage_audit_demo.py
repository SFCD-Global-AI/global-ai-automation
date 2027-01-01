"""Demo: Recipe test coverage audit (plan/simulation)."""
import json
import automation_recipe_test_coverage_audit as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.recipe_test_coverage_audit_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
