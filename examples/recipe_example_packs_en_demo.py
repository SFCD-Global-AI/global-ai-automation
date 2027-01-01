"""Demo: Recipe example packs EN (plan/simulation)."""
import json
import automation_recipe_example_packs_en as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.recipe_example_packs_en_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
