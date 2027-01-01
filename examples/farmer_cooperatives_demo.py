"""Demo: Farmer cooperatives (plan/simulation)."""
import json
import automation_farmer_cooperatives as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.farmer_cooperatives_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
