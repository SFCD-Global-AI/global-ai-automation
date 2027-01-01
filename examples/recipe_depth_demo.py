"""Demo: Recipe depth audit and deepening (plan/simulation only)."""
import json
import automation_recipe_depth as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.recipe_depth_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
