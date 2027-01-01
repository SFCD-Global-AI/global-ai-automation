"""Demo: Food bank logistics testable categories (plan/simulation only)."""
import json
import automation_food_bank_logistics as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.food_bank_logistics_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
