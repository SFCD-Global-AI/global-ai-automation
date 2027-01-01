"""Demo: Recipe naming audit (plan/simulation)."""
import json
import automation_recipe_naming_audit as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.recipe_naming_audit_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
