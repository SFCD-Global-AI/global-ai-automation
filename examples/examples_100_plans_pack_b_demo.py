"""Demo: Examples 100 plans pack B (plan/simulation)."""
import json
import automation_examples_100_plans_pack_b as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.examples_100_plans_pack_b_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
