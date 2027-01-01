"""Demo: Deep recipe pack builder (plan/simulation only)."""
import json
import automation_deep_recipe_pack as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.deep_recipe_pack_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
