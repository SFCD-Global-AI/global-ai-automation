"""Demo: Deepen top 100 recipes (plan/simulation)."""
import json
import automation_deepen_top_100_recipes as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.deepen_top_100_recipes_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
