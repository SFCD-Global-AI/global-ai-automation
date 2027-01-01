"""Demo: Island logistics (plan/simulation)."""
import json
import automation_island_logistics as m

if __name__ == "__main__":
    print(json.dumps({"catalog": m.island_logistics_catalog(), "sample": m._sample(), "self_check": m.run_all_tests()}, ensure_ascii=False, indent=2))
