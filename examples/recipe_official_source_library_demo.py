"""Demo: Recipe official-source library (plan/simulation)."""
import json
import automation_recipe_official_source_library as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.recipe_official_source_library_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
