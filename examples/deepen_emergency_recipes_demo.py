"""Demo: Deepen emergency recipes (plan/simulation)."""
import json
import automation_deepen_emergency_recipes as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.deepen_emergency_recipes_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
